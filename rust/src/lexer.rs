//! Lexer for the MATLAB-ish subset. Separators (`;`, newlines)
//! matter only for statement boundaries and line continuation,
//! so they are emitted as tokens. Comments (`%` to EOL) and
//! `%{ %}` block comments are dropped.

#[derive(Clone, Debug, PartialEq)]
pub enum Tok {
    Num(f64),
    Str(String),
    Ident(String),
    // punctuation / operators
    Plus,
    Minus,
    Star,
    Slash,
    Backslash,
    Caret,
    DotStar,
    DotSlash,
    DotBackslash,
    DotCaret,
    Eq, // =
    EqEq,
    Ne,
    Lt,
    Le,
    Gt,
    Ge,
    And2, // &&
    Or2,  // ||
    Amp,  // &
    Pipe, // |
    Tilde, // ~
    Colon,
    Comma,
    Semi,
    Newline,
    LParen,
    RParen,
    LBracket,
    RBracket,
    LBrace,
    RBrace,
    Dot, // .
    Quote, // ' transpose (contextual)
    Ellipsis, // ...
    Eof,
}

#[derive(Clone, Debug)]
pub struct Token {
    pub tok: Tok,
    pub line: usize,
    /// Whitespace (or a comment) preceded this token. Needed
    /// for the `[1 -2]` vs `[1-2]` matrix-literal rule.
    pub space_before: bool,
}

pub fn lex(src: &str) -> Result<Vec<Token>, String> {
    let bytes: Vec<char> = src.chars().collect();
    let mut i = 0usize;
    let mut line = 1usize;
    let mut out: Vec<Token> = Vec::new();
    let n = bytes.len();
    let mut pending_space = false;
    macro_rules! push {
        ($tok:expr) => {{
            out.push(Token { tok: $tok, line, space_before: pending_space });
            pending_space = false;
        }};
    }

    while i < n {
        let c = bytes[i];
        match c {
            ' ' | '\t' | '\r' => { pending_space = true; i += 1; }
            '\n' => {
                push!(Tok::Newline);
                line += 1;
                i += 1;
            }
            '%' => {
                pending_space = true;
                // Block comment %{ ... %}
                let is_block_open = i + 1 < n && bytes[i + 1] == '{';
                if is_block_open {
                    i += 2;
                    let mut depth = 1;
                    while i < n && depth > 0 {
                        if bytes[i] == '%' && i + 1 < n && bytes[i + 1] == '{' {
                            depth += 1;
                            i += 2;
                        } else if bytes[i] == '}' && i + 1 < n && bytes[i + 1] == '%' {
                            depth -= 1;
                            i += 2;
                        } else {
                            if bytes[i] == '\n' {
                                line += 1;
                            }
                            i += 1;
                        }
                    }
                } else {
                    while i < n && bytes[i] != '\n' {
                        i += 1;
                    }
                }
            }
            '\'' => {
                // After an operand-ending token this is transpose;
                // otherwise it starts a string literal.
                let prev_operand = matches!(
                    out.last().map(|t| &t.tok),
                    Some(
                        Tok::Ident(_)
                            | Tok::Num(_)
                            | Tok::RParen
                            | Tok::RBracket
                            | Tok::RBrace
                            | Tok::Quote
                    )
                );
                if prev_operand {
                    push!(Tok::Quote);
                    i += 1;
                    continue;
                }
                // String literal (no escapes in MATLAB strings; '' is an embedded quote)
                i += 1;
                let mut s = String::new();
                let mut closed = false;
                while i < n {
                    if bytes[i] == '\'' {
                        if i + 1 < n && bytes[i + 1] == '\'' {
                            s.push('\'');
                            i += 2;
                        } else {
                            i += 1;
                            closed = true;
                            break;
                        }
                    } else if bytes[i] == '\n' {
                        break;
                    } else {
                        s.push(bytes[i]);
                        i += 1;
                    }
                }
                if !closed {
                    return Err(format!("line {}: unterminated string", line));
                }
                push!(Tok::Str(s));
            }
            _ if c.is_ascii_digit()
                || (c == '.' && i + 1 < n && bytes[i + 1].is_ascii_digit()) =>
            {
                let start = i;
                let mut seen_dot = false;
                while i < n
                    && (bytes[i].is_ascii_digit()
                        || (bytes[i] == '.' && !seen_dot
                            && !(i + 1 < n && bytes[i + 1] == '.')))
                {
                    if bytes[i] == '.' {
                        seen_dot = true;
                    }
                    i += 1;
                }
                if i < n && (bytes[i] == 'e' || bytes[i] == 'E') {
                    let mut j = i + 1;
                    if j < n && (bytes[j] == '+' || bytes[j] == '-') {
                        j += 1;
                    }
                    if j < n && bytes[j].is_ascii_digit() {
                        i = j;
                        while i < n && bytes[i].is_ascii_digit() {
                            i += 1;
                        }
                    }
                }
                let text: String = bytes[start..i].iter().collect();
                let v: f64 = text
                    .parse()
                    .map_err(|_| format!("line {}: bad number '{}'", line, text))?;
                push!(Tok::Num(v));
            }
            _ if c.is_ascii_alphabetic() || c == '_' => {
                let start = i;
                while i < n && (bytes[i].is_ascii_alphanumeric() || bytes[i] == '_') {
                    i += 1;
                }
                let name: String = bytes[start..i].iter().collect();
                push!(Tok::Ident(name));
            }
            '.' => {
                if i + 2 < n && bytes[i + 1] == '.' && bytes[i + 2] == '.' {
                    // line continuation: skip to end of line (and its newline)
                    pending_space = true;
                    i += 3;
                    while i < n && bytes[i] != '\n' {
                        i += 1;
                    }
                    if i < n {
                        i += 1;
                        line += 1;
                    }
                } else if i + 1 < n && bytes[i + 1] == '*' {
                    push!(Tok::DotStar);
                    i += 2;
                } else if i + 1 < n && bytes[i + 1] == '/' {
                    push!(Tok::DotSlash);
                    i += 2;
                } else if i + 1 < n && bytes[i + 1] == '\\' {
                    push!(Tok::DotBackslash);
                    i += 2;
                } else if i + 1 < n && bytes[i + 1] == '^' {
                    push!(Tok::DotCaret);
                    i += 2;
                } else {
                    push!(Tok::Dot);
                    i += 1;
                }
            }
            '+' => {
                push!(Tok::Plus);
                i += 1;
            }
            '-' => {
                push!(Tok::Minus);
                i += 1;
            }
            '*' => {
                push!(Tok::Star);
                i += 1;
            }
            '/' => {
                push!(Tok::Slash);
                i += 1;
            }
            '\\' => {
                push!(Tok::Backslash);
                i += 1;
            }
            '^' => {
                push!(Tok::Caret);
                i += 1;
            }
            '=' => {
                if i + 1 < n && bytes[i + 1] == '=' {
                    push!(Tok::EqEq);
                    i += 2;
                } else {
                    push!(Tok::Eq);
                    i += 1;
                }
            }
            '~' => {
                if i + 1 < n && bytes[i + 1] == '=' {
                    push!(Tok::Ne);
                    i += 2;
                } else {
                    push!(Tok::Tilde);
                    i += 1;
                }
            }
            '<' => {
                if i + 1 < n && bytes[i + 1] == '=' {
                    push!(Tok::Le);
                    i += 2;
                } else {
                    push!(Tok::Lt);
                    i += 1;
                }
            }
            '>' => {
                if i + 1 < n && bytes[i + 1] == '=' {
                    push!(Tok::Ge);
                    i += 2;
                } else {
                    push!(Tok::Gt);
                    i += 1;
                }
            }
            '&' => {
                if i + 1 < n && bytes[i + 1] == '&' {
                    push!(Tok::And2);
                    i += 2;
                } else {
                    push!(Tok::Amp);
                    i += 1;
                }
            }
            '|' => {
                if i + 1 < n && bytes[i + 1] == '|' {
                    push!(Tok::Or2);
                    i += 2;
                } else {
                    push!(Tok::Pipe);
                    i += 1;
                }
            }
            ':' => {
                push!(Tok::Colon);
                i += 1;
            }
            ',' => {
                push!(Tok::Comma);
                i += 1;
            }
            ';' => {
                push!(Tok::Semi);
                i += 1;
            }
            '(' => {
                push!(Tok::LParen);
                i += 1;
            }
            ')' => {
                push!(Tok::RParen);
                i += 1;
            }
            '[' => {
                push!(Tok::LBracket);
                i += 1;
            }
            ']' => {
                push!(Tok::RBracket);
                i += 1;
            }
            '{' => {
                push!(Tok::LBrace);
                i += 1;
            }
            '}' => {
                push!(Tok::RBrace);
                i += 1;
            }
            _ => {
                return Err(format!("line {}: unexpected character '{}'", line, c));
            }
        }
    }
    push!(Tok::Eof);
    Ok(out)
}
