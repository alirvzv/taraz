//! Taraz command-line driver.
//!
//! Usage:
//!   taraz                     interactive REPL
//!   taraz <script.m> [args]   run a script file
//!   taraz -e '<source>'       run a snippet
//!   taraz --version | --help

use std::collections::HashMap;
use std::io::{BufRead, IsTerminal, Write};

use taraz::eval::Session;
use taraz::value::Value;
use taraz::{STAGE, VERSION};

fn print_usage() {
    println!("taraz {} — {}", VERSION, STAGE);
    println!();
    println!("USAGE:");
    println!("  taraz                    interactive REPL (subset; see rust/PLAN-fa.md)");
    println!("  taraz <script.m> [args]  run a script file (extra args ignored in M1)");
    println!("  taraz -e '<source>'      run a source snippet");
    println!("  taraz --version          print version");
    println!("  taraz --help             this help");
}

fn run_with(
    session: &mut Session,
    vars: &mut HashMap<String, Value>,
    src: &str,
) -> Result<(), String> {
    let mut out: Vec<String> = Vec::new();
    session.run(src, vars, &mut out)?;
    for line in &out {
        println!("{}", line);
    }
    Ok(())
}

fn repl() -> i32 {
    let stdin = std::io::stdin();
    let tty = stdin.is_terminal();
    let mut session = Session::new();
    let mut vars: HashMap<String, Value> = HashMap::new();
    if tty {
        println!("taraz {} ({}) — REPL subset. Type 'exit' or Ctrl-D to quit.", VERSION, STAGE);
    }
    let mut reader = stdin.lock();
    loop {
        if tty {
            print!(">> ");
            let _ = std::io::stdout().flush();
        }
        let mut line = String::new();
        match reader.read_line(&mut line) {
            Ok(0) => break,
            Ok(_) => {}
            Err(_) => break,
        }
        let trimmed = line.trim();
        if trimmed == "exit" || trimmed == "quit" {
            break;
        }
        if trimmed.is_empty() {
            continue;
        }
        match run_with(&mut session, &mut vars, &line) {
            Ok(()) => {}
            Err(e) => eprintln!("Error: {}", e),
        }
    }
    0
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let code = real_main(&args);
    std::process::exit(code);
}

fn real_main(args: &[String]) -> i32 {
    let mut session = Session::new();
    let mut vars: HashMap<String, Value> = HashMap::new();
    match args.first().map(|s| s.as_str()) {
        None => repl(),
        Some("--help") | Some("-h") => {
            print_usage();
            0
        }
        Some("--version") | Some("-V") => {
            println!("taraz {}", VERSION);
            0
        }
        Some("-e") => match args.get(1) {
            Some(src) => match run_with(&mut session, &mut vars, src) {
                Ok(()) => 0,
                Err(e) => {
                    eprintln!("Error: {}", e);
                    1
                }
            },
            None => {
                eprintln!("taraz: -e requires a source argument");
                2
            }
        },
        Some(file) => match std::fs::read_to_string(file) {
            Ok(src) => match run_with(&mut session, &mut vars, &src) {
                Ok(()) => 0,
                Err(e) => {
                    eprintln!("Error: {}", e);
                    1
                }
            },
            Err(e) => {
                eprintln!("taraz: cannot read '{}': {}", file, e);
                1
            }
        },
    }
}
