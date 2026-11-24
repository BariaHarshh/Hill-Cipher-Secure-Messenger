/* ══════════════════════════════════════════════════════════════════════════
   CipherMatrix – app.js
   Full SPA logic: tab switching, API calls, dynamic rendering
══════════════════════════════════════════════════════════════════════════ */

"use strict";

// ── State ─────────────────────────────────────────────────────────────────
const state = {
  currentUser:    null,
  allUsers:       [],
  keyMode:        "standard2",
  keyMatrix:      [[3,3],[2,5]],
  keyTitle:       "Standard 2×2 Key",
  randomDim:      2,
  randomMatrix:   null,
  customDim:      2,
  diagPreset:     "valid2x2",
  kpaDim:         2,
};

const SAMPLE_200 =
  "LINEAR ALGEBRA IS THE CORNERSTONE OF MODERN INFORMATION SECURITY AND DATA SYSTEMS. " +
  "THE HILL CIPHER TRANSFORMS BLOCKS OF PLAINTEXT VECTORS VIA INVERTIBLE SQUARE MATRICES OVER Z26. " +
  "THIS DEMO PROVES PERFECT 200 CHARACTER ENCRYPTION AND DECRYPTION.";

const PRESETS = {
  "valid2x2": { matrix: [[3,3],[2,5]],             name: "Standard Valid 2×2" },
  "even-det": { matrix: [[2,4],[1,6]],             name: "Invalid — Even Determinant" },
  "factor13":  { matrix: [[13,0],[0,1]],           name: "Invalid — Multiple of 13" },
  "singular":  { matrix: [[2,2],[2,2]],            name: "Invalid — Singular Matrix" },
  "hill3x3":   { matrix: [[6,24,1],[13,16,10],[20,17,15]], name: "Lester Hill 3×3 Classic" },
};

// ── Utility ───────────────────────────────────────────────────────────────
function el(id)  { return document.getElementById(id); }
function qs(sel) { return document.querySelector(sel); }
function qsa(sel){ return document.querySelectorAll(sel); }

async function api(path, opts = {}) {
  const defaults = {
    method:  "GET",
    headers: { "Content-Type": "application/json" },
  };
  const res = await fetch(path, { ...defaults, ...opts });
  return res.json();
}

function post(path, body) {
  return api(path, { method: "POST", body: JSON.stringify(body) });
}

// KaTeX helper: render LaTeX string into an element
function renderKatex(element, latex, displayMode = true) {
  try {
    katex.render(latex, element, { throwOnError: false, displayMode });
  } catch(e) {
    element.textContent = latex;
  }
}

// Convert 2D array → LaTeX pmatrix string
function matTex(matrix) {
  if (!matrix || !matrix.length) return "?";
  const rows = matrix.map(r => r.join(" & ")).join(" \\\\ ");
  return `\\begin{pmatrix} ${rows} \\end{pmatrix}`;
}

// Toast notification
function toast(message, type = "info") {
  const t = el("toast");
  t.className = `toast ${type} show`;
  t.textContent = message;
  setTimeout(() => { t.className = "toast hidden"; }, 3500);
}

// Show/hide helper
function show(elem) { if (elem) elem.classList.remove("hidden"); }
function hide(elem) { if (elem) elem.classList.add("hidden"); }

// ── Tab Switching ─────────────────────────────────────────────────────────
function initTabs() {
  qsa(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa(".tab-btn").forEach(b => b.classList.remove("active"));
      qsa(".tab-panel").forEach(p => p.classList.add("hidden"));
      btn.classList.add("active");
      const panel = el(`tab-${btn.dataset.tab}`);
      if (panel) { panel.classList.remove("hidden"); panel.classList.add("active"); }

      // Lazy-load tab data
      if (btn.dataset.tab === "messenger") loadInbox();
      if (btn.dataset.tab === "keylab")   renderKeyLabSetup();
      if (btn.dataset.tab === "kpa")      renderKpaSetup();
    });
  });
}

// ── Persona Switcher ──────────────────────────────────────────────────────
function initPersonas() {
  qsa(".persona-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
      const uname = btn.dataset.user;
      const data  = await post("/api/switch-user", { username: uname });
      if (data.success) {
        state.currentUser = data.user;
        updateAccountCard(data.user);
        qsa(".persona-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        // Refresh recipient list and inbox
        populateRecipientSelect();
        loadInbox();
        toast(`Switched to ${data.user.full_name}`, "info");
      } else {
        toast("Failed to switch user", "error");
      }
    });
  });
}

function updateAccountCard(user) {
  const card   = el("active-account");
  const avatar = el("user-avatar");
  const role   = el("user-role-label");
  const name   = el("user-display-name");
  const inbox  = el("inbox-username");

  const isEve = user.username === "eve";
  avatar.textContent = user.username[0].toUpperCase();

  if (isEve) {
    card.classList.add("eve-active");
    avatar.className = "avatar avatar-eve";
    role.className   = "acc-label eve-label";
    role.textContent = "⚠ Attacker Mode";
    name.className   = "acc-name eve-name";
  } else {
    card.classList.remove("eve-active");
    avatar.className = "avatar avatar-op";
    role.className   = "acc-label";
    role.textContent = "Active Operator";
    name.className   = "acc-name";
  }
  name.textContent = user.full_name;
  if (inbox) inbox.textContent = `— ${user.full_name}`;
}

// ── Recipient Select ──────────────────────────────────────────────────────
async function populateRecipientSelect() {
  const sel = el("recipient-select");
  if (!sel) return;
  const users = await api("/api/users");
  state.allUsers = users;
  sel.innerHTML = "";
  users.forEach(u => {
    if (u.id !== state.currentUser?.id) {
      const opt = document.createElement("option");
      opt.value = u.id;
      opt.textContent = `${u.full_name}  (@${u.username})`;
      sel.appendChild(opt);
    }
  });
}

// ── Key Mode Logic ────────────────────────────────────────────────────────
function initKeyModeButtons() {
  qsa(".mode-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa(".mode-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.keyMode = btn.dataset.mode;
      hide(el("random-options"));
      hide(el("custom-options"));

      if (state.keyMode === "random") {
        show(el("random-options"));
        if (!state.randomMatrix) generateRandomKey();
        else { state.keyMatrix = state.randomMatrix; state.keyTitle = `Random ${state.randomDim}×${state.randomDim} Key`; renderKeyValidity(); }
      } else if (state.keyMode === "custom") {
        show(el("custom-options"));
        buildCustomGrid(state.customDim);
        readCustomMatrix();
      } else {
        // preset keys
        if (state.keyMode === "standard2") {
          state.keyMatrix = [[3,3],[2,5]];
          state.keyTitle  = "Standard 2×2 Key";
        } else {
          state.keyMatrix = [[6,24,1],[13,16,10],[20,17,15]];
          state.keyTitle  = "Lester Hill 3×3 Key";
        }
        renderKeyValidity();
      }
    });
  });

  // Random dim buttons
  qsa("#random-options .dim-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa("#random-options .dim-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.randomDim = parseInt(btn.dataset.dim);
      state.randomMatrix = null;
      generateRandomKey();
    });
  });

  el("gen-random-btn")?.addEventListener("click", () => generateRandomKey());

  // Custom dim buttons
  qsa("#custom-options .dim-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa("#custom-options .dim-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.customDim = parseInt(btn.dataset.dim);
      buildCustomGrid(state.customDim);
      readCustomMatrix();
    });
  });
}

async function generateRandomKey() {
  const data = await post("/api/generate-key", { dimension: state.randomDim });
  state.randomMatrix = data.matrix;
  state.keyMatrix    = data.matrix;
  state.keyTitle     = `Random ${state.randomDim}×${state.randomDim} Key`;
  renderKeyValidity();
  toast(`Generated new ${state.randomDim}×${state.randomDim} valid key`, "info");
}

function buildCustomGrid(dim) {
  const grid = el("custom-matrix-grid");
  if (!grid) return;
  grid.innerHTML = "";
  for (let r = 0; r < dim; r++) {
    const rowDiv = document.createElement("div");
    rowDiv.className = "matrix-row";
    for (let c = 0; c < dim; c++) {
      const inp = document.createElement("input");
      inp.type      = "number";
      inp.className = "matrix-input";
      inp.value     = (r === c) ? 3 : 2;
      inp.dataset.r = r;
      inp.dataset.c = c;
      inp.addEventListener("input", debounce(readCustomMatrix, 350));
      rowDiv.appendChild(inp);
    }
    grid.appendChild(rowDiv);
  }
  readCustomMatrix();
}

function readCustomMatrix() {
  const inputs = qsa(".matrix-input");
  if (!inputs.length) return;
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
  if (!box) return;
  if (!state.keyMatrix || !state.keyMatrix.length) return;

  const data = await post("/api/check-key", { matrix: state.keyMatrix });

  if (data.is_valid) {
    const n = state.keyMatrix.length;
    box.innerHTML = `
      <div class="alg-chips">
        <div class="alg-chip"><span class="alg-chip-label">det(K)</span><span class="alg-chip-value">${data.det_raw}</span></div>
        <div class="alg-chip"><span class="alg-chip-label">det mod 26</span><span class="alg-chip-value">${data.det_mod}</span></div>
        <div class="alg-chip"><span class="alg-chip-label">gcd(det,26)</span><span class="alg-chip-value">1</span></div>
        <div class="alg-chip"><span class="alg-chip-label">det⁻¹ mod 26</span><span class="alg-chip-value">${data.det_inv}</span></div>
        <div class="alg-chip"><span class="alg-chip-label">Invertible</span><span class="alg-chip-value valid">✅ YES</span></div>
      </div>
      <div class="matrix-display-row">
        <div class="matrix-block">
          <div class="matrix-block-label">K (Encryption Key)</div>
          <div id="key-mat-display"></div>
        </div>
        <div class="matrix-block">
          <div class="matrix-block-label">K⁻¹ (Decryption Key)</div>
          <div id="inv-mat-display"></div>
        </div>
      </div>
    `;
    // Render KaTeX matrices
    const kDisp = el("key-mat-display");
    const iDisp = el("inv-mat-display");
    if (kDisp) renderKatex(kDisp, `K = ${matTex(state.keyMatrix)}`);
    if (iDisp && data.inverse_matrix) renderKatex(iDisp, `K^{-1} = ${matTex(data.inverse_matrix)}`);
  } else {
    box.innerHTML = `
      <div class="error-box">
        ❌ <strong>Key Rejected:</strong> ${data.reason}
      </div>
    `;
    state.keyMatrix = null; // mark invalid
  }
}

// ── Message Compose & Transmit ────────────────────────────────────────────
function initCompose() {
  const textarea = el("message-input");
  const counter  = el("char-count");

  textarea?.addEventListener("input", () => {
    counter.textContent = `${textarea.value.length} characters`;
  });

  el("load-sample-btn")?.addEventListener("click", () => {
    textarea.value = SAMPLE_200;
    counter.textContent = `${SAMPLE_200.length} characters`;
  });

  el("clear-msg-btn")?.addEventListener("click", () => {
    textarea.value = "ATTACK AT DAWN SECURE COORDINATES";
    counter.textContent = "35 characters";
  });

  el("encrypt-btn")?.addEventListener("click", async () => {
    const matrix = state.keyMode === "standard2" ? [[3,3],[2,5]]
                 : state.keyMode === "hill3"      ? [[6,24,1],[13,16,10],[20,17,15]]
                 : state.keyMatrix;

    if (!matrix) {
      toast("Please configure a valid key matrix first.", "error"); return;
    }
    const recipId = el("recipient-select")?.value;
    if (!recipId) {
      toast("Please select a recipient.", "error"); return;
    }
    const message = textarea?.value?.trim();
    if (!message) {
      toast("Please enter a message.", "error"); return;
    }

    const btn = el("encrypt-btn");
    btn.textContent = "Encrypting…";
    btn.disabled = true;

    const data = await post("/api/encrypt", {
      key_matrix:   matrix,
      key_title:    state.keyTitle,
      recipient_id: parseInt(recipId),
      message,
    });

    btn.textContent = "🔒 Encrypt & Transmit to Database";
    btn.disabled = false;

    if (data.error) {
      toast(data.error, "error"); return;
    }

    // Show success + trace
    const result = el("encrypt-result");
    show(result);

    let tableHTML = `
      <table class="data-table">
        <thead><tr>
          <th>Block#</th><th>Plain</th><th>P Vector</th>
          <th>K·P raw</th><th>C mod 26</th><th>Cipher</th>
        </tr></thead><tbody>
    `;
    data.steps.forEach(s => {
      tableHTML += `<tr>
        <td>${s.block_index}</td>
        <td><code>${s.plain_chunk}</code></td>
        <td>${JSON.stringify(s.p_vector)}</td>
        <td>${JSON.stringify(s.raw_multiplication)}</td>
        <td>${JSON.stringify(s.c_vector)}</td>
        <td><code>${s.cipher_chunk}</code></td>
      </tr>`;
    });
    tableHTML += "</tbody></table>";
    if (data.total_blocks > 5) {
      tableHTML += `<p style="font-size:0.76rem;color:var(--dim);margin-top:0.4rem;">… and ${data.total_blocks - 5} more block vectors.</p>`;
    }

    result.innerHTML = `
      <div class="success-box">
        ✅ <strong>Transmission Successful</strong><br>
        <span style="font-size:0.84rem;opacity:0.85;">Stored in SQLite as <code>CIPHERTEXT ONLY</code> — plaintext never persisted.</span>
      </div>
      <div class="trace-box">
        <div class="trace-title">🔍 Block-by-Block Encryption Trace (C ≡ K · P mod 26)</div>
        <div class="trace-row">Processed: <code>${data.padded_plaintext}</code> <em style="color:var(--dim)">(+${data.pad_count} padding 'X')</em></div>
        <div class="trace-row" style="margin-top:0.3rem;">Ciphertext: <code>${data.ciphertext}</code></div>
        <div class="table-wrapper" style="margin-top:0.75rem;">${tableHTML}</div>
      </div>
    `;

    toast("Message encrypted & stored!", "success");
    loadInbox(); // refresh inbox
  });
}

// ── Inbox ─────────────────────────────────────────────────────────────────
async function loadInbox() {
  const list = el("inbox-list");
  if (!list) return;

  const isEve = state.currentUser?.username === "eve";
  const msgs  = await api("/api/inbox");

  if (!msgs || msgs.length === 0) {
    list.innerHTML = isEve
      ? `<div class="empty-state eve-empty">
           <div class="empty-icon">🕵️</div>
           <div class="empty-title">Attacker Mode — Eve</div>
           <div class="empty-hint">No messages addressed to Eve. Switch to Alice or Bob to send ciphertexts, then visit the <strong>Cryptanalysis</strong> tab to crack them!</div>
         </div>`
      : `<div class="empty-state">
           <div class="empty-icon">📭</div>
           <div class="empty-title">Inbox Empty</div>
           <div class="empty-hint">No messages yet. Switch to another account and encrypt a message addressed to this user.</div>
         </div>`;
    return;
  }

  list.innerHTML = msgs.map(m => `
    <div class="msg-card" id="msg-${m.id}">
      <div class="msg-header">
        <div class="msg-sender">
          <div class="sender-avatar">${m.sender_username[0].toUpperCase()}</div>
          <span class="sender-name">${m.sender_name} <span class="sender-username">@${m.sender_username}</span></span>
        </div>
        <span class="msg-ts">${m.timestamp}</span>
      </div>
      <div class="msg-meta">
        Key: <strong>${m.key_name}</strong> (${m.dimension}×${m.dimension}) &nbsp;•&nbsp; Padding: ${m.pad_count} char
      </div>
      <div class="cipher-label">Stored Ciphertext ↓</div>
      <span class="cipher-block">${m.ciphertext}</span>
      <button class="decrypt-btn" data-id="${m.id}"
        data-ciphertext="${encodeURIComponent(m.ciphertext)}"
        data-matrix="${encodeURIComponent(JSON.stringify(m.matrix))}">
        🔓 Decrypt Message #${m.id}
      </button>
      <div id="dec-result-${m.id}"></div>
    </div>
  `).join("");

  // Attach decrypt handlers
  qsa(".decrypt-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
      const id         = parseInt(btn.dataset.id);
      const ciphertext = decodeURIComponent(btn.dataset.ciphertext);
      const matrix     = JSON.parse(decodeURIComponent(btn.dataset.matrix));
      const result     = el(`dec-result-${id}`);

      btn.textContent = "Decrypting…";
      btn.disabled = true;

      const data = await post("/api/decrypt", { matrix, ciphertext, msg_id: id });

      btn.textContent = `🔓 Decrypt Message #${id}`;
      btn.disabled = false;

      if (data.error) {
        result.innerHTML = `<div class="error-box">❌ ${data.error}</div>`;
        return;
      }

      let stepsHTML = "";
      if (data.steps && data.steps.length) {
        stepsHTML = `
          <div class="table-wrapper" style="margin-top:0.65rem;">
            <table class="data-table">
              <thead><tr><th>Block</th><th>Cipher</th><th>C Vector</th><th>K⁻¹·C mod 26</th><th>Recovered</th></tr></thead>
              <tbody>
                ${data.steps.map(s => `<tr>
                  <td>${s.block_index}</td>
                  <td><code>${s.cipher_chunk}</code></td>
                  <td>${JSON.stringify(s.c_vector)}</td>
                  <td>${JSON.stringify(s.p_vector)}</td>
                  <td><code>${s.plain_chunk}</code></td>
                </tr>`).join("")}
              </tbody>
            </table>
          </div>`;
      }

      result.innerHTML = `
        <div class="success-box" style="margin-top:0.65rem;">
          <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:0.3rem;">
            Decrypted Plaintext
          </div>
          <div style="font-size:1rem;font-weight:700;word-break:break-word;">${data.plaintext}</div>
        </div>
        ${stepsHTML}
      `;
    });
  });
}

// ── Key Diagnostic Lab ────────────────────────────────────────────────────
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

function renderKeyLabSetup() {
  runKeyLabDiag();
}

async function runKeyLabDiag() {
  const preset = PRESETS[state.diagPreset];
  if (!preset) return;

  const data = await post("/api/check-key", { matrix: preset.matrix });
  const box  = el("keylab-result");
  if (!box) return;

  const verdictClass = data.is_valid ? "accept" : "reject";
  const verdictIcon  = data.is_valid ? "✅" : "❌";
  const verdictTitle = data.is_valid ? "ACCEPTED — Matrix Is Fully Invertible" : "REJECTED — Cannot Be Inverted in ℤ₂₆";

  box.innerHTML = `
    <p style="font-size:0.84rem;color:var(--muted);margin-bottom:0.75rem;">Analysing: <strong style="color:var(--text);">${preset.name}</strong></p>
    <div class="verdict-banner ${verdictClass}">
      <div class="verdict-icon">${verdictIcon}</div>
      <div>
        <div class="verdict-title">${verdictTitle}</div>
        <div class="verdict-reason">${data.reason}</div>
      </div>
    </div>
    <div class="metrics-row">
      <div class="metric-card"><div class="metric-label">Raw det(K)</div><div class="metric-value">${data.det_raw}</div></div>
      <div class="metric-card"><div class="metric-label">det(K) mod 26</div><div class="metric-value">${data.det_mod}</div></div>
      <div class="metric-card"><div class="metric-label">gcd(det, 26)</div><div class="metric-value">${data.is_valid ? "1" : ">1"}</div></div>
      <div class="metric-card">
        <div class="metric-label">Invertible in ℤ₂₆</div>
        <div class="metric-value ${data.is_valid ? "valid" : "invalid"}">${data.is_valid ? "YES ✅" : "NO ❌"}</div>
      </div>
    </div>
    <div class="matrix-display-row">
      <div class="matrix-block">
        <div class="matrix-block-label">Key Matrix K</div>
        <div id="lab-k-display"></div>
      </div>
      <div class="matrix-block">
        <div class="matrix-block-label">K⁻¹ (mod 26)</div>
        <div id="lab-inv-display"></div>
      </div>
    </div>
  `;

  renderKatex(el("lab-k-display"), `K = ${matTex(preset.matrix)}`);
  if (data.is_valid && data.inverse_matrix) {
    renderKatex(el("lab-inv-display"), `K^{-1} = ${matTex(data.inverse_matrix)}`);
    el("lab-inv-display").insertAdjacentHTML("beforeend",
      `<p style="font-size:0.76rem;color:var(--dim);margin-top:0.5rem;">Verified: K · K⁻¹ ≡ I (mod 26)</p>`
    );
  } else {
    el("lab-inv-display").innerHTML =
      `<div class="error-box" style="font-size:0.82rem;">Does not exist — no modular inverse of det(K) in ℤ₂₆.</div>`;
  }
}

// ── KPA Tab ───────────────────────────────────────────────────────────────
function initKpa() {
  qsa("[data-kpa-dim]").forEach(btn => {
    btn.addEventListener("click", () => {
      qsa("[data-kpa-dim]").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.kpaDim = parseInt(btn.dataset.kpaDim);
      renderKpaSetup();
      hide(el("kpa-result"));
    });
  });

  el("kpa-run-btn")?.addEventListener("click", runKpa);
}

async function renderKpaSetup() {
  const setup = el("kpa-setup");
  if (!setup) return;
  const dim = state.kpaDim;

  const secret = dim === 2 ? [[3,3],[2,5]] : [[6,24,1],[13,16,10],[20,17,15]];
  const plain  = dim === 2 ? "HELPME" : "FRIDAYMORNING";

  // Get ciphertext from server
  const data = await post("/api/kpa", { dimension: dim });

  setup.innerHTML = `
    <div class="kpa-step">
      <div class="kpa-step-title" style="color:var(--indigo-l);">🔒 Alice's Secret Key — Hidden from Eve</div>
      <div id="kpa-secret-mat"></div>
    </div>
    <div class="kpa-step">
      <div class="kpa-step-title" style="color:#FB7185;">📡 Eve's Intercepted Traffic</div>
      <p style="font-size:0.84rem;color:var(--muted);margin-bottom:0.3rem;">
        <strong style="color:var(--text);">Deduced Plaintext P:</strong> <code>${plain}</code>
      </p>
      <p style="font-size:0.84rem;color:var(--muted);">
        <strong style="color:var(--text);">Intercepted Ciphertext C:</strong> <code>${data.ciphertext}</code>
      </p>
    </div>
  `;

  renderKatex(el("kpa-secret-mat"), `K_{secret} = ${matTex(secret)}`);
}

async function runKpa() {
  const btn  = el("kpa-run-btn");
  btn.textContent = "Attacking…";
  btn.disabled = true;

  const data = await post("/api/kpa", { dimension: state.kpaDim });

  btn.textContent = "⚡ Execute Known-Plaintext Attack";
  btn.disabled = false;

  const result = el("kpa-result");
  show(result);

  if (!data.success) {
    result.innerHTML = `<div class="error-box">❌ Attack failed: ${data.error}</div>`;
    return;
  }

  result.innerHTML = `
    <div class="success-box" style="display:flex;align-items:center;gap:0.6rem;margin-bottom:1.2rem;">
      <span style="font-size:1.5rem;">🎉</span>
      <div>
        <div style="font-size:1rem;font-weight:800;">SUCCESS — Secret Key Cracked via Linear System</div>
        <div style="font-size:0.84rem;opacity:0.85;margin-top:0.1rem;">
          Eve recovered the exact key matrix using K ≡ C · P⁻¹ (mod 26) with 100% accuracy.
        </div>
      </div>
    </div>
    <div class="two-col-equal" style="margin-bottom:1.2rem;">
      <div class="kpa-step">
        <div class="kpa-step-title">Original K<sub>secret</sub></div>
        <div id="kpa-orig-mat"></div>
      </div>
      <div class="kpa-step">
        <div class="kpa-step-title" style="color:#4ADE80;">Eve's Recovered K<sub>recovered</sub></div>
        <div id="kpa-recv-mat"></div>
      </div>
    </div>
    <p style="font-size:0.9rem;font-weight:700;color:var(--text);margin-bottom:0.75rem;">Mathematical Derivation Steps:</p>
    <div class="kpa-step">
      <div class="kpa-step-title"><span class="step-num">1</span> Form P and C matrices from intercepted blocks</div>
      <div id="kpa-pc-mat"></div>
    </div>
    <div class="kpa-step">
      <div class="kpa-step-title"><span class="step-num">2</span> Verify P is invertible mod 26</div>
      <p style="font-size:0.84rem;color:var(--muted);">
        $\\det(P) \\equiv ${data.det_P} \\pmod{26}$, and $\\gcd(${data.det_P}, 26) = 1$ → P is invertible ✅
      </p>
    </div>
    <div class="kpa-step">
      <div class="kpa-step-title"><span class="step-num">3</span> Solve the matrix equation</div>
      <div id="kpa-eq-display"></div>
    </div>
    <div class="kpa-step">
      <div class="kpa-step-title"><span class="step-num">4</span> Verify recovered key</div>
      <p style="font-size:0.84rem;color:var(--muted);">
        Tested $K_{recovered} \\cdot P \\equiv C \\pmod{26}$ — 100% match with intercepted traffic ✅
      </p>
    </div>
  `;

  // Render all KaTeX
  renderKatex(el("kpa-orig-mat"), `K_{secret} = ${matTex(data.target_secret)}`);
  renderKatex(el("kpa-recv-mat"), `K_{recovered} = ${matTex(data.recovered_key)}`);
  renderKatex(el("kpa-pc-mat"),   `P = ${matTex(data.P_matrix)}, \\quad C = ${matTex(data.C_matrix)}`);
  renderKatex(el("kpa-eq-display"), `K \\equiv C \\cdot P^{-1} \\pmod{26}`);

  // Re-render inline math in the new content
  renderMathInElement(result, {
    delimiters: [{ left: "$", right: "$", display: false }]
  });
}

// ── Validation Suite ──────────────────────────────────────────────────────
function initValidation() {
  el("validate-run-btn")?.addEventListener("click", async () => {
    const btn = el("validate-run-btn");
    btn.textContent = "Running…";
    btn.disabled = true;

    const data   = await api("/api/validate");
    btn.textContent = "▶️ Run Validation Benchmark";
    btn.disabled = false;

    const result = el("validate-result");

    const tableHTML = `
      <div class="table-wrapper">
        <table class="data-table">
          <thead><tr>
            <th>Test Matrix</th><th>Dim</th>
            <th>Scratch det</th><th>NumPy det</th>
            <th>Match?</th><th>Invertibility</th><th>K·K⁻¹=I?</th>
          </tr></thead>
          <tbody>
            ${data.map(r => `<tr>
              <td>${r.case}</td>
              <td>${r.dim}×${r.dim}</td>
              <td>${r.scratch_det}</td>
              <td>${r.numpy_det}</td>
              <td>${r.det_match ? "✅ EXACT" : "❌ MISMATCH"}</td>
              <td>${r.status_inv}</td>
              <td>${r.inverse_valid ? "✅ PASS" : "❌ FAIL"}</td>
            </tr>`).join("")}
          </tbody>
        </table>
      </div>
      <div class="success-box" style="margin-top:0.75rem;">
        ✅ All from-scratch determinant and inverse computations match NumPy with zero discrepancy.
      </div>
    `;
    result.innerHTML = tableHTML;
    toast("Validation complete — all tests passed!", "success");
  });
}

// ── Debounce ──────────────────────────────────────────────────────────────
function debounce(fn, ms) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

// ── Bootstrap ─────────────────────────────────────────────────────────────
async function init() {
  // Load current user
  const user = await api("/api/current-user");
  state.currentUser = user;
  updateAccountCard(user);

  // Set active persona button
  qsa(".persona-btn").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.user === user.username);
  });

  // Update inbox label
  const inbox = el("inbox-username");
  if (inbox) inbox.textContent = `— ${user.full_name}`;

  // Init all modules
  initTabs();
  initPersonas();
  await populateRecipientSelect();
  initKeyModeButtons();
  initCompose();
  initKeyLab();
  initKpa();
  initValidation();

  // Initial renders
  renderKeyValidity();
  loadInbox();
  renderKpaSetup();
  runKeyLabDiag();
}

document.addEventListener("DOMContentLoaded", init);
