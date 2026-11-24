"""Math Engine Package for Hill Cipher Messenger"""
from .core_matrix import (
    matrix_shape,
    matrix_multiply,
    matrix_vector_multiply,
    matrix_transpose,
    matrix_scalar_multiply,
    matrix_mod,
    identity_matrix,
    matrix_minor,
    determinant,
    cofactor_matrix,
    adjugate_matrix,
    extended_gcd,
    mod_inverse,
    matrix_mod_inverse,
    check_key_validity,
    generate_valid_key
)
from .hill_cipher import HillCipher
from .linear_systems import (
    solve_matrix_equation_mod,
    known_plaintext_attack
)
from .validation import (
    validate_matrix_multiply,
    validate_determinant,
    validate_transpose,
    validate_modular_inverse,
    run_comprehensive_validation_suite
)

__all__ = [
    "matrix_shape",
    "matrix_multiply",
    "matrix_vector_multiply",
    "matrix_transpose",
    "matrix_scalar_multiply",
    "matrix_mod",
    "identity_matrix",
    "matrix_minor",
    "determinant",
    "cofactor_matrix",
    "adjugate_matrix",
    "extended_gcd",
    "mod_inverse",
    "matrix_mod_inverse",
    "check_key_validity",
    "generate_valid_key",
    "HillCipher",
    "solve_matrix_equation_mod",
    "known_plaintext_attack",
    "validate_matrix_multiply",
    "validate_determinant",
    "validate_transpose",
    "validate_modular_inverse",
    "run_comprehensive_validation_suite"
]
