//! `taraz` binary (Rust core) — CLI entry point.
//!
//! Milestone 0: argument handling only (`--version`, `--help`, and
//! `-e <src>` which currently reports the source length and exits).
//! The interpreter itself lands at Milestone 1; `-e` will then
//! evaluate MATLAB-syntax source exactly like the Python build.

use std::process::ExitCode;

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        None | Some("--help") | Some("-h") => {
            println!("taraz {} ({})", taraz::VERSION, taraz::STAGE);
            println!();
            println!("Usage:");
            println!("  taraz --version        print version");
            println!("  taraz -e \"<source>\"   evaluate source (Milestone 1+)");
            println!("  taraz <script.m>       run a script file (Milestone 1+)");
            ExitCode::SUCCESS
        }
        Some("--version") | Some("-V") => {
            println!("taraz {} ({})", taraz::VERSION, taraz::STAGE);
            ExitCode::SUCCESS
        }
        Some("-e") => match args.get(1) {
            Some(src) => {
                // M0 stub: proves argument plumbing end-to-end (and
                // in CI) without pretending to interpret anything.
                eprintln!(
                    "taraz: interpreter core not landed yet ({}); \
                     received {} bytes of source",
                    taraz::STAGE,
                    src.len()
                );
                ExitCode::FAILURE
            }
            None => {
                eprintln!("taraz: -e needs a source argument");
                ExitCode::FAILURE
            }
        },
        Some(path) => {
            eprintln!(
                "taraz: script execution not landed yet ({}): {}",
                taraz::STAGE, path
            );
            ExitCode::FAILURE
        }
    }
}
