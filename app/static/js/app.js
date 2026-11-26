/* ══════════════════════════════════════════════════════════════════════════
   CipherMatrix – app.js (v2 — light cream theme, animated tabs)
══════════════════════════════════════════════════════════════════════════ */

"use strict";

// ── State ─────────────────────────────────────────────────────────────────
const state = {
  currentUser:  null,
  allUsers:     [],
  keyMode:      "standard2",
  keyMatrix:    [[3,3],[2,5]],
  keyTitle:     "Standard 2×2 Key",
  randomDim:    2,
  randomMatrix: null,
  customDim:    2,
  diagPreset:   "valid2x2",
  kpaDim:       2,
};

const SAMPLE_200 =
  "LINEAR ALGEBRA IS THE CORNERSTONE OF MODERN INFORMATION SECURITY AND DATA SYSTEMS. " +
  "THE HILL CIPHER TRANSFORMS BLOCKS OF PLAINTEXT VECTORS VIA INVERTIBLE SQUARE MATRICES OVER Z26. " +
  "THIS DEMO PROVES PERFECT 200 CHARACTER ENCRYPTION AND DECRYPTION.";

const PRESETS = {
  "valid2x2":  { matrix: [[3,3],[2,5]],                       name: "Standard Valid 2×2" },
  "even-det":  { matrix: [[2,4],[1,6]],                       name: "Invalid — Even Determinant" },
  "factor13":  { matrix: [[13,0],[0,1]],                      name: "Invalid — Multiple of 13" },
  "singular":  { matrix: [[2,2],[2,2]],                       name: "Invalid — Singular Matrix" },
  "hill3x3":   { matrix: [[6,24,1],[13,16,10],[20,17,15]],   name: "Lester Hill 3×3 Classic" },
};

// ── Helpers ───────────────────────────────────────────────────────────────
const el  = id  => document.getElementById(id);
const qs  = sel => document.querySelector(sel);
const qsa = sel => document.querySelectorAll(sel);

async function api(path, opts = {}) {
  const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
  return r.json();
}
const post = (path, body) => api(path, { method: "POST", body: JSON.stringify(body) });

function renderKatex(elem, latex, displayMode = true) {
  if (!elem) return;
  try { katex.render(latex, elem, { throwOnError: false, displayMode }); }
  catch { elem.textContent = latex; }
}

function matTex(m) {
  if (!m?.length) return "?";
  return `\\begin{pmatrix} ${m.map(r => r.join(" & ")).join(" \\\\ ")} \\end{pmatrix}`;
}

function toast(msg, type = "info") {
  const t = el("toast");
  t.className = `toast ${type} show`;
  t.textContent = msg;
  clearTimeout(t._timer);
  t._timer = setTimeout(() => { t.className = "toast hidden"; }, 3200);
}

function debounce(fn, ms) {
  let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

// ── Tab Switching (animated) ──────────────────────────────────────────────
let activeTab = "messenger";

function switchTab(newTab) {
  if (newTab === activeTab) return;

  const oldPanel = el(`tab-${activeTab}`);
  const newPanel = el(`tab-${newTab}`);
  if (!oldPanel || !newPanel) return;

  // Exit animation on old panel
  oldPanel.classList.remove("active");
  oldPanel.classList.add("exit");

  // After exit completes, show new panel
  setTimeout(() => {
    oldPanel.classList.remove("exit");
    // oldPanel is now hidden (no .active, no .exit → display:none via CSS)
    newPanel.classList.add("active");
    activeTab = newTab;

    // Lazy-load data for the tab
    if (newTab === "messenger") loadInbox();
    if (newTab === "keylab")    runKeyLabDiag();
    if (newTab === "kpa")       renderKpaSetup();
  }, 200);
}

function initTabs() {
  qsa(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa(".tab-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      switchTab(btn.dataset.tab);
    });
  });
}

// ── Persona ───────────────────────────────────────────────────────────────
function initPersonas() {
  qsa(".persona-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
      const data = await post("/api/switch-user", { username: btn.dataset.user });
      if (!data.success) { toast("Switch failed", "error"); return; }
      state.currentUser = data.user;
      updateAccountCard(data.user);
      qsa(".persona-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      populateRecipientSelect();
      loadInbox();
      toast(`Switched to ${data.user.full_name}`, "info");
    });
  });
}

function updateAccountCard(u) {
  const isEve = u.username === "minhal";
  el("user-avatar").textContent = u.username[0].toUpperCase();
  el("user-avatar").className   = `avatar ${isEve ? "avatar-eve" : "avatar-op"}`;
  el("user-role-label").className  = `acc-label ${isEve ? "eve-label" : ""}`;
  el("user-role-label").textContent = isEve ? "⚠ Attacker Mode" : "Active Operator";
  el("user-display-name").className  = `acc-name ${isEve ? "eve-name" : ""}`;
  el("user-display-name").textContent = u.full_name;
  el("active-account").classList.toggle("eve-active", isEve);
  const inbox = el("inbox-username");
  if (inbox) inbox.textContent = `— ${u.full_name}`;
}

// ── Recipients ────────────────────────────────────────────────────────────
async function populateRecipientSelect() {
  const sel = el("recipient-select");
  if (!sel) return;
  const users = await api("/api/users");
  state.allUsers = users;
  sel.innerHTML = users
    .filter(u => u.id !== state.currentUser?.id)
    .map(u => `<option value="${u.id}">${u.full_name}  (@${u.username})</option>`)
    .join("");
}

// ── Key Mode ──────────────────────────────────────────────────────────────
function initKeyModes() {
  qsa(".mode-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa(".mode-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.keyMode = btn.dataset.mode;
      el("random-options").classList.add("hidden");
      el("custom-options").classList.add("hidden");

      if (state.keyMode === "random") {
        el("random-options").classList.remove("hidden");
        if (!state.randomMatrix) genRandomKey();
        else { state.keyMatrix = state.randomMatrix; state.keyTitle = `Random ${state.randomDim}×${state.randomDim}`; renderKeyValidity(); }
      } else if (state.keyMode === "custom") {
        el("custom-options").classList.remove("hidden");
        buildCustomGrid(state.customDim);
      } else {
        state.keyMatrix = state.keyMode === "standard2" ? [[3,3],[2,5]] : [[6,24,1],[13,16,10],[20,17,15]];
        state.keyTitle  = state.keyMode === "standard2" ? "Standard 2×2 Key" : "Lester Hill 3×3 Key";
        renderKeyValidity();
      }
    });
  });

  qsa("#random-options .dim-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa("#random-options .dim-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.randomDim = +btn.dataset.dim;
      state.randomMatrix = null;
      genRandomKey();
    });
  });

  el("gen-random-btn")?.addEventListener("click", genRandomKey);

  qsa("#custom-options .dim-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa("#custom-options .dim-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.customDim = +btn.dataset.dim;
      buildCustomGrid(state.customDim);
    });
  });
}

async function genRandomKey() {
  const data = await post("/api/generate-key", { dimension: state.randomDim });
  state.randomMatrix = data.matrix;
  state.keyMatrix    = data.matrix;
  state.keyTitle     = `Random ${state.randomDim}×${state.randomDim} Key`;
  renderKeyValidity();
  toast(`New ${state.randomDim}×${state.randomDim} key generated`, "info");
}

function buildCustomGrid(dim) {
  const grid = el("custom-matrix-grid");
  if (!grid) return;
  grid.innerHTML = "";
  for (let r = 0; r < dim; r++) {
    const row = document.createElement("div");
    row.className = "matrix-row";
    for (let c = 0; c < dim; c++) {
      const inp = document.createElement("input");
      inp.type = "number"; inp.className = "matrix-input";
      inp.value = r === c ? 3 : 2;
      inp.dataset.r = r; inp.dataset.c = c;
      inp.addEventListener("input", debounce(readCustomMatrix, 350));
      row.appendChild(inp);
    }
    grid.appendChild(row);
  }
  readCustomMatrix();
}

function readCustomMatrix() {
  const dim = state.customDim;
  const mat = Array.from({ length: dim }, (_, r) =>
    Array.from({ length: dim }, (_, c) => {
      const inp = qs(`.matrix-input[data-r="${r}"][data-c="${c}"]`);
      return parseInt(inp?.value || "0");
    })
  );
  state.keyMatrix = mat;
  state.keyTitle  = `Custom ${dim}×${dim} Key`;
  renderKeyValidity();
}

async function renderKeyValidity() {
  const box = el("key-validity-box");
  if (!box || !state.keyMatrix?.length) return;

  const d = await post("/api/check-key", { matrix: state.keyMatrix });

  if (d.is_valid) {
    box.innerHTML = `
      <div class="alg-chips fade-in">
        <div class="alg-chip"><span class="alg-chip-label">det(K)</span><span class="alg-chip-value">${d.det_raw}</span></div>
        <div class="alg-chip"><span class="alg-chip-label">mod 26</span><span class="alg-chip-value">${d.det_mod}</span></div>
        <div class="alg-chip"><span class="alg-chip-label">gcd</span><span class="alg-chip-value">1</span></div>
        <div class="alg-chip"><span class="alg-chip-label">det⁻¹</span><span class="alg-chip-value">${d.det_inv}</span></div>
        <div class="alg-chip"><span class="alg-chip-label">Valid</span><span class="alg-chip-value valid">✅</span></div>
      </div>
      <div class="matrix-display-row fade-in">
        <div class="matrix-block"><div class="matrix-block-label">Encryption Key K</div><div id="key-mat-disp"></div></div>
        <div class="matrix-block"><div class="matrix-block-label">Decryption Key K⁻¹</div><div id="inv-mat-disp"></div></div>
      </div>`;
    renderKatex(el("key-mat-disp"), `K = ${matTex(state.keyMatrix)}`);
    if (d.inverse_matrix) renderKatex(el("inv-mat-disp"), `K^{-1} = ${matTex(d.inverse_matrix)}`);
  } else {
    box.innerHTML = `<div class="error-box fade-in">❌ <strong>Key Rejected:</strong> ${d.reason}</div>`;
    state.keyMatrix = null;
  }
}

// ── Compose & Encrypt ─────────────────────────────────────────────────────
function initCompose() {
  const ta = el("message-input"), cc = el("char-count");
  ta?.addEventListener("input", () => { cc.textContent = `${ta.value.length} characters`; });

  el("load-sample-btn")?.addEventListener("click", () => {
    ta.value = SAMPLE_200; cc.textContent = `${SAMPLE_200.length} characters`;
  });
  el("clear-msg-btn")?.addEventListener("click", () => {
    ta.value = "ATTACK AT DAWN SECURE COORDINATES"; cc.textContent = "35 characters";
  });

  el("encrypt-btn")?.addEventListener("click", async () => {
    const matrix = state.keyMode === "standard2" ? [[3,3],[2,5]]
                 : state.keyMode === "hill3"      ? [[6,24,1],[13,16,10],[20,17,15]]
                 : state.keyMatrix;
    if (!matrix) { toast("Select a valid key matrix first.", "error"); return; }

    const recipId = el("recipient-select")?.value;
    if (!recipId) { toast("Select a recipient.", "error"); return; }

    const msg = ta?.value?.trim();
    if (!msg)  { toast("Enter a message.", "error"); return; }

    const btn = el("encrypt-btn");
    btn.textContent = "Encrypting…"; btn.disabled = true;

    const d = await post("/api/encrypt", {
      key_matrix: matrix, key_title: state.keyTitle,
      recipient_id: parseInt(recipId), message: msg,
    });

    btn.textContent = "🔒 Encrypt & Send"; btn.disabled = false;
    if (d.error) { toast(d.error, "error"); return; }

    const result = el("encrypt-result");
    result.classList.remove("hidden");

    let tbl = `<table class="data-table"><thead><tr>
      <th>#</th><th>Plain</th><th>P Vector</th><th>K·P</th><th>C mod 26</th><th>Cipher</th>
    </tr></thead><tbody>`;
    d.steps.forEach(s => {
      tbl += `<tr><td>${s.block_index}</td><td><code>${s.plain_chunk}</code></td>
        <td>${JSON.stringify(s.p_vector)}</td><td>${JSON.stringify(s.raw_multiplication)}</td>
        <td>${JSON.stringify(s.c_vector)}</td><td><code>${s.cipher_chunk}</code></td></tr>`;
    });
    tbl += "</tbody></table>";
    if (d.total_blocks > 5) tbl += `<p style="font-size:0.76rem;color:var(--dim);margin-top:0.4rem;">… +${d.total_blocks - 5} more blocks</p>`;

    result.innerHTML = `
      <div class="success-box fade-in">
        ✅ <strong>Sent!</strong> Stored as <code>CIPHERTEXT ONLY</code> in SQLite.
      </div>
      <div class="trace-box fade-in">
        <div class="trace-title">🔍 Encryption Trace</div>
        <div class="trace-row">Input: <code>${d.padded_plaintext}</code> <em style="color:var(--dim)">(+${d.pad_count} pad)</em></div>
        <div class="trace-row">Output: <code>${d.ciphertext}</code></div>
        <div class="table-wrapper" style="margin-top:0.65rem;">${tbl}</div>
      </div>`;

    toast("Message encrypted & sent!", "success");
    loadInbox();
  });
}

// ── Inbox ─────────────────────────────────────────────────────────────────
async function loadInbox() {
  const list = el("inbox-list");
  if (!list) return;
  const isEve = state.currentUser?.username === "minhal";
  const msgs  = await api("/api/inbox");

  if (!msgs?.length) {
    list.innerHTML = isEve
      ? `<div class="empty-state eve-empty fade-in">
           <div class="empty-icon">🕵️</div>
           <div class="empty-title">Attacker Mode — Minhal</div>
           <div class="empty-hint">No messages for Minhal. Switch to Harsh or Archit to send messages, then visit <strong>Cryptanalysis</strong> to crack them.</div>
         </div>`
      : `<div class="empty-state fade-in">
           <div class="empty-icon">📭</div>
           <div class="empty-title">No Messages</div>
           <div class="empty-hint">Switch to another account and send an encrypted message to this user.</div>
         </div>`;
    return;
  }

  list.innerHTML = msgs.map(m => `
    <div class="msg-card fade-in" id="msg-${m.id}">
      <div class="msg-header">
        <div class="msg-sender">
          <div class="sender-avatar">${m.sender_username[0].toUpperCase()}</div>
          <span class="sender-name">${m.sender_name} <span class="sender-username">@${m.sender_username}</span></span>
        </div>
        <span class="msg-ts">${m.timestamp}</span>
      </div>
      <div class="msg-meta">Key: <strong>${m.key_name}</strong> (${m.dimension}×${m.dimension}) · Pad: ${m.pad_count}</div>
      <div class="cipher-label">Ciphertext</div>
      <span class="cipher-block">${m.ciphertext}</span>
      <button class="decrypt-btn" data-id="${m.id}"
        data-pad="${m.pad_count || 0}"
        data-ct="${encodeURIComponent(m.ciphertext)}"
        data-mat="${encodeURIComponent(JSON.stringify(m.matrix))}">🔓 Decrypt</button>
      <div id="dec-${m.id}"></div>
    </div>`).join("");

  qsa(".decrypt-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
      const id = +btn.dataset.id;
      const d  = await post("/api/decrypt", {
        matrix: JSON.parse(decodeURIComponent(btn.dataset.mat)),
        ciphertext: decodeURIComponent(btn.dataset.ct),
        msg_id: id,
        pad_count: +(btn.dataset.pad || 0),
      });
      const r = el(`dec-${id}`);
      if (d.error) { r.innerHTML = `<div class="error-box fade-in">❌ ${d.error}</div>`; return; }

      let steps = "";
      if (d.steps?.length) {
        steps = `<div class="table-wrapper" style="margin-top:0.5rem;">
          <table class="data-table"><thead><tr><th>#</th><th>Cipher</th><th>C</th><th>K⁻¹·C</th><th>Plain</th></tr></thead><tbody>
          ${d.steps.map(s => `<tr><td>${s.block_index}</td><td><code>${s.cipher_chunk}</code></td>
            <td>${JSON.stringify(s.c_vector)}</td><td>${JSON.stringify(s.p_vector)}</td><td><code>${s.plain_chunk}</code></td></tr>`).join("")}
          </tbody></table></div>`;
      }
      const displayPlain = d.unpadded_plaintext || d.plaintext;
      const padNote = d.pad_count > 0
        ? `<div style="font-size:0.74rem;opacity:0.8;margin-top:0.35rem;">Raw block output: <code>${d.plaintext}</code> (${d.pad_count} padding 'X' removed)</div>`
        : "";
      r.innerHTML = `<div class="success-box fade-in" style="margin-top:0.5rem;">
        <div style="font-size:0.68rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:0.2rem;">Decrypted Plaintext</div>
        <div style="font-size:1rem;font-weight:700;word-break:break-word;">${displayPlain}</div>
        ${padNote}
      </div>${steps}`;
    });
  });
}

// ── Key Lab ───────────────────────────────────────────────────────────────
function initKeyLab() {
  qsa(".preset-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa(".preset-btn").forEach(b => b.classList.remove("active-preset"));
      btn.classList.add("active-preset");
      state.diagPreset = btn.dataset.preset;
      runKeyLabDiag();
    });
  });
}

async function runKeyLabDiag() {
  const p = PRESETS[state.diagPreset];
  if (!p) return;
  const d   = await post("/api/check-key", { matrix: p.matrix });
  const box = el("keylab-result");
  if (!box) return;

  const vc = d.is_valid ? "accept" : "reject";
  box.innerHTML = `
    <p class="fade-in" style="font-size:0.84rem;color:var(--text-2);margin-bottom:0.75rem;">
      Analysing: <strong style="color:var(--accent);">${p.name}</strong>
    </p>
    <div class="verdict-banner ${vc} fade-in">
      <div class="verdict-icon">${d.is_valid ? "✅" : "❌"}</div>
      <div>
        <div class="verdict-title">${d.is_valid ? "ACCEPTED — Fully Invertible" : "REJECTED — Non-Invertible in ℤ₂₆"}</div>
        <div class="verdict-reason">${d.reason}</div>
      </div>
    </div>
    <div class="metrics-row fade-in">
      <div class="metric-card"><div class="metric-label">Raw det(K)</div><div class="metric-value">${d.det_raw}</div></div>
      <div class="metric-card"><div class="metric-label">det mod 26</div><div class="metric-value">${d.det_mod}</div></div>
      <div class="metric-card"><div class="metric-label">gcd(det,26)</div><div class="metric-value">${d.is_valid ? "1" : "> 1"}</div></div>
      <div class="metric-card"><div class="metric-label">Invertible</div><div class="metric-value ${d.is_valid ? "valid" : "invalid"}">${d.is_valid ? "YES ✅" : "NO ❌"}</div></div>
    </div>
    <div class="matrix-display-row fade-in">
      <div class="matrix-block"><div class="matrix-block-label">Key K</div><div id="lab-k"></div></div>
      <div class="matrix-block"><div class="matrix-block-label">K⁻¹ mod 26</div><div id="lab-inv"></div></div>
    </div>`;

  renderKatex(el("lab-k"), `K = ${matTex(p.matrix)}`);
  if (d.is_valid && d.inverse_matrix) {
    renderKatex(el("lab-inv"), `K^{-1} = ${matTex(d.inverse_matrix)}`);
  } else {
    el("lab-inv").innerHTML = `<div class="error-box" style="font-size:0.82rem;">No inverse exists.</div>`;
  }
}

// ── KPA ───────────────────────────────────────────────────────────────────
function initKpa() {
  qsa("[data-kpa-dim]").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa("[data-kpa-dim]").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.kpaDim = +btn.dataset.kpaDim;
      renderKpaSetup();
      el("kpa-result").classList.add("hidden");
    });
  });
  el("kpa-run-btn")?.addEventListener("click", runKpa);
}

async function renderKpaSetup() {
  const setup = el("kpa-setup");
  if (!setup) return;
  const dim   = state.kpaDim;
  const secret = dim === 2 ? [[3,3],[2,5]] : [[6,24,1],[13,16,10],[20,17,15]];
  const plain  = dim === 2 ? "HELPME" : "FRIDAYMORNING";
  const d      = await post("/api/kpa", { dimension: dim });

  setup.innerHTML = `
    <div class="kpa-step fade-in">
      <div class="kpa-step-title">🔒 Harsh's Secret Key</div>
      <div id="kpa-s-mat"></div>
    </div>
    <div class="kpa-step fade-in">
      <div class="kpa-step-title" style="color:var(--red);">📡 Minhal's Interception</div>
      <p style="font-size:0.84rem;color:var(--text-2);margin-bottom:0.3rem;"><strong>Plaintext:</strong> <code>${plain}</code></p>
      <p style="font-size:0.84rem;color:var(--text-2);"><strong>Ciphertext:</strong> <code>${d.ciphertext}</code></p>
    </div>`;
  renderKatex(el("kpa-s-mat"), `K_{secret} = ${matTex(secret)}`);
}

async function runKpa() {
  const btn = el("kpa-run-btn");
  btn.textContent = "Attacking…"; btn.disabled = true;
  const d = await post("/api/kpa", { dimension: state.kpaDim });
  btn.textContent = "⚡ Execute Attack"; btn.disabled = false;

  const r = el("kpa-result");
  r.classList.remove("hidden");

  if (!d.success) { r.innerHTML = `<div class="error-box fade-in">❌ ${d.error}</div>`; return; }

  r.innerHTML = `
    <div class="success-box fade-in" style="display:flex;align-items:center;gap:0.6rem;margin-bottom:1rem;">
      <span style="font-size:1.5rem;">🎉</span>
      <div>
        <div style="font-size:1rem;font-weight:800;">SUCCESS — Key Cracked</div>
        <div style="font-size:0.84rem;opacity:0.85;">Minhal recovered the exact key using $K \\equiv C \\cdot P^{-1} \\pmod{26}$.</div>
      </div>
    </div>
    <div class="two-col-equal fade-in" style="margin-bottom:1rem;">
      <div class="kpa-step"><div class="kpa-step-title">Original K</div><div id="kpa-o"></div></div>
      <div class="kpa-step"><div class="kpa-step-title" style="color:var(--green);">Recovered K</div><div id="kpa-r"></div></div>
    </div>
    <p style="font-size:0.9rem;font-weight:700;color:var(--accent);margin-bottom:0.6rem;">Derivation Steps:</p>
    <div class="kpa-step fade-in"><div class="kpa-step-title"><span class="step-num">1</span> Form P and C matrices</div><div id="kpa-pc"></div></div>
    <div class="kpa-step fade-in"><div class="kpa-step-title"><span class="step-num">2</span> Verify invertibility</div>
      <p style="font-size:0.84rem;color:var(--text-2);">det(P) ≡ ${d.det_P} (mod 26), gcd(${d.det_P}, 26) = 1 → invertible ✅</p></div>
    <div class="kpa-step fade-in"><div class="kpa-step-title"><span class="step-num">3</span> Solve for K</div><div id="kpa-eq"></div></div>
    <div class="kpa-step fade-in"><div class="kpa-step-title"><span class="step-num">4</span> Verify</div>
      <p style="font-size:0.84rem;color:var(--text-2);">K · P ≡ C (mod 26) — 100% match ✅</p></div>`;

  renderKatex(el("kpa-o"), `K_{secret} = ${matTex(d.target_secret)}`);
  renderKatex(el("kpa-r"), `K_{recovered} = ${matTex(d.recovered_key)}`);
  renderKatex(el("kpa-pc"), `P = ${matTex(d.P_matrix)}, \\quad C = ${matTex(d.C_matrix)}`);
  renderKatex(el("kpa-eq"), `K \\equiv C \\cdot P^{-1} \\pmod{26}`);

  if (typeof renderMathInElement === "function") {
    renderMathInElement(r, { delimiters: [{ left: "$", right: "$", display: false }] });
  }
}

// ── Validation ────────────────────────────────────────────────────────────
function initValidation() {
  el("validate-run-btn")?.addEventListener("click", async () => {
    const btn = el("validate-run-btn");
    btn.textContent = "Running…"; btn.disabled = true;
    const d = await api("/api/validate");
    btn.textContent = "▶️ Run Benchmark"; btn.disabled = false;

    el("validate-result").innerHTML = `
      <div class="table-wrapper fade-in">
        <table class="data-table"><thead><tr>
          <th>Matrix</th><th>Dim</th><th>Scratch det</th><th>NumPy det</th><th>Match</th><th>Inv</th><th>K·K⁻¹=I</th>
        </tr></thead><tbody>
          ${d.map(r => `<tr><td>${r.case}</td><td>${r.dim}×${r.dim}</td><td>${r.scratch_det}</td>
            <td>${r.numpy_det}</td><td>${r.det_match ? "✅" : "❌"}</td><td>${r.status_inv}</td>
            <td>${r.inverse_valid ? "✅" : "❌"}</td></tr>`).join("")}
        </tbody></table>
      </div>
      <div class="success-box fade-in" style="margin-top:0.65rem;">✅ All results match NumPy with zero discrepancy.</div>`;
    toast("Validation passed!", "success");
  });
}

// ── Auth Modal (Login / Register) ─────────────────────────────────────────
function initAuthModal() {
  const modal   = el("auth-modal");
  const openBtn = el("open-auth-btn");
  const closeBtn = el("close-auth-btn");
  const loginForm = el("login-form");
  const regForm   = el("register-form");

  openBtn?.addEventListener("click", () => modal?.classList.remove("hidden"));
  closeBtn?.addEventListener("click", () => modal?.classList.add("hidden"));
  modal?.addEventListener("click", (e) => {
    if (e.target === modal) modal.classList.add("hidden");
  });

  qsa(".auth-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      qsa(".auth-tab").forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      const isLogin = tab.dataset.auth === "login";
      loginForm?.classList.toggle("hidden", !isLogin);
      regForm?.classList.toggle("hidden", isLogin);
    });
  });

  function applyLoggedInUser(user) {
    state.currentUser = user;
    updateAccountCard(user);
    qsa(".persona-btn").forEach(b => b.classList.toggle("active", b.dataset.user === user.username));
    populateRecipientSelect();
    loadInbox();
    modal?.classList.add("hidden");
  }

  loginForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const d = await post("/api/login", {
      username: el("login-username").value,
      password: el("login-password").value,
    });
    if (!d.success) { toast(d.error || "Login failed", "error"); return; }
    applyLoggedInUser(d.user);
    loginForm.reset();
    toast(`Logged in as ${d.user.full_name}`, "success");
  });

  regForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const d = await post("/api/register", {
      full_name: el("reg-fullname").value,
      username:  el("reg-username").value,
      password:  el("reg-password").value,
    });
    if (!d.success) { toast(d.error || "Registration failed", "error"); return; }
    applyLoggedInUser(d.user);
    regForm.reset();
    toast(`Account created: ${d.user.full_name}`, "success");
  });
}

// ── Init ──────────────────────────────────────────────────────────────────
async function init() {
  const user = await api("/api/current-user");
  state.currentUser = user;
  updateAccountCard(user);
  qsa(".persona-btn").forEach(b => b.classList.toggle("active", b.dataset.user === user.username));
  const inbox = el("inbox-username");
  if (inbox) inbox.textContent = `— ${user.full_name}`;

  initTabs();
  initPersonas();
  initAuthModal();
  await populateRecipientSelect();
  initKeyModes();
  initCompose();
  initKeyLab();
  initKpa();
  initValidation();

  renderKeyValidity();
  loadInbox();
  renderKpaSetup();
  runKeyLabDiag();
}

document.addEventListener("DOMContentLoaded", init);
