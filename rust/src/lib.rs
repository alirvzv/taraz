//! Taraz (Rust core) — free MATLAB-syntax numerical language with a
//! built-in Industrial Engineering / Operations Research toolbox.
//!
//! Status: Milestone 0 (scaffold). The interpreter core (lexer,
//! parser, evaluator, matrix value type) lands incrementally per
//! `PLAN-fa.md`; every landed piece is covered by the golden
//! corpus in `tests/golden/` diffed against the Python reference
//! implementation in the repository root.
//!
//! Design notes (learned from the Python implementation, see
//! PLAN-fa.md): no hook chains, no lazy-registration placeholders,
//! no interpreter-method patching. Builtins are plain functions
//! in a static table; dispatch is one match, not a wrapper stack.

/// Crate version, kept in lock-step with `Cargo.toml`.
pub const VERSION: &str = env!("CARGO_PKG_VERSION");

/// Milestone marker reported by `--version` until the evaluator lands.
pub const STAGE: &str = "M0 scaffold";

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_reported() {
        assert!(!super::VERSION.is_empty());
        assert!(super::VERSION.starts_with("0."));
    }
}
