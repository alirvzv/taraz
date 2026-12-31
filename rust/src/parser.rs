//! Recursive-descent parser for the M1 language subset.
//!
//! Statement separators (`;`, newline, `,`) are significant at
//! statement level only. Keywords are contextual identifiers:
//! `if`, `for`, `while`, `function`, `elseif`, `else`, `end`.

use crate::ast::*;
use crate::lexer::{Tok, Token};

pub struct Parser {
    toks: Vec<Token>,
    pos: usize,
    /// >0 while inside a `[...]` / `{...}` literal (for the
    /// `[1 -2]` element-separator rule).
    matrix_depth: usize,
}

type PResult<T> = Result<T, String>;

const BLOCK_ENDERS: [&str; 6] = ["end", "elseif", "else", "endfor", "endwhile", "endfunction"];

impl Parser {
    pub fn new(toks: Vec<Token>) -> Parser {
        Parser { toks, pos: 0, matrix_depth: 0 }
    }

    fn peek(&self) -> &Tok {
        &self.toks[self.pos.min(self.toks.len() - 1)].tok
    }
    fn peek_tok(&self) -> &Token {
        &self.toks[self.pos.min(self.toks.len() - 1)]
    }
    fn peek_at_tok(&self, k: usize) -> &Token {
        &self.toks[(self.pos + k).min(self.toks.len() - 1)]
    }
    fn bump(&mut self) -> Tok {
        let t = self.toks[self.pos.min(self.toks.len() - 1)].tok.clone();
        if self.pos < self.toks.len() - 1 {
            self.pos += 1;
        }
        t
    }
    fn at(&self, t: &Tok) -> bool {
        self.peek() == t
    }
    fn eat(&mut self, t: &Tok) -> bool {
        if self.at(t) {
            self.bump();
            true
        } else {
            false
        }
    }
    fn err(&self, msg: &str) -> String {
        format!("line {}: {}", self.peek_tok().line, msg)
    }
    fn expect(&mut self, t: &Tok, what: &str) -> PResult<Tok> {
        if self.at(t) {
            Ok(self.bump())
        } else {
            Err(self.err(&format!("expected {}", what)))
        }
    }
    fn ident_name(&self) -> Option<String> {
        match self.peek() {
            Tok::Ident(s) => Some(s.clone()),
            _ => None,
        }
    }
    fn at_kw(&self, kw: &str) -> bool {
        matches!(self.peek(), Tok::Ident(s) if s == kw)
    }
    fn at_block_ender(&self) -> Option<String> {
        match self.peek() {
            Tok::Ident(s) if BLOCK_ENDERS.contains(&s.as_str()) => Some(s.clone()),
            _ => None,
        }
    }
    fn skip_seps(&mut self) {
        while matches!(self.peek(), Tok::Semi | Tok::Newline | Tok::Comma) {
            self.bump();
        }
    }
    fn skip_newlines(&mut self) {
        while matches!(self.peek(), Tok::Newline | Tok::Comma) {
            self.bump();
        }
    }

    // ---- program / blocks ----

    pub fn parse_program(&mut self) -> PResult<Vec<Stmt>> {
        let (stmts, ender) = self.parse_block(&[])?;
        if let Some(kw) = ender {
            return Err(self.err(&format!("unexpected '{}'", kw)));
        }
        if !self.at(&Tok::Eof) {
            return Err(self.err("unexpected token"));
        }
        Ok(stmts)
    }

    /// Parse statements until EOF or a block-ender keyword.
    /// Leaves `pos` at the ender; returns its name.
    fn parse_block(&mut self, _ctx: &[&str]) -> PResult<(Vec<Stmt>, Option<String>)> {
        let mut stmts = Vec::new();
        loop {
            self.skip_seps();
            if self.at(&Tok::Eof) {
                return Ok((stmts, None));
            }
            if let Some(kw) = self.at_block_ender() {
                let _ = _ctx;
                return Ok((stmts, Some(kw)));
            }
            stmts.push(self.parse_stmt()?);
        }
    }

    fn expect_end(&mut self) -> PResult<()> {
        match self.peek().clone() {
            Tok::Ident(s) if BLOCK_ENDERS.contains(&s.as_str()) && s != "elseif" && s != "else" => {
                self.bump();
                Ok(())
            }
            _ => Err(self.err("expected 'end'")),
        }
    }

    fn parse_stmt(&mut self) -> PResult<Stmt> {
        // keywords
        if self.at_kw("function") {
            return Ok(Stmt::Function(self.parse_function_def()?));
        }
        if self.at_kw("if") {
            return self.parse_if();
        }
        if self.at_kw("for") {
            return self.parse_for();
        }
        if self.at_kw("while") {
            return self.parse_while();
        }
        if self.at_kw("return") {
            self.bump();
            return Ok(Stmt::Return);
        }
        if self.at_kw("break") {
            self.bump();
            return Ok(Stmt::Break);
        }
        if self.at_kw("continue") {
            self.bump();
            return Ok(Stmt::Continue);
        }
        // `[u, v] = ...` multi-assign lookahead
        if self.at(&Tok::LBracket) {
            if let Some(targets) = self.try_multi_assign_lookahead() {
                // consume `[` idents `]` `=`
                self.bump();
                loop {
                    self.skip_newlines();
                    match self.peek().clone() {
                        Tok::Ident(name) => {
                            self.bump();
                            let _ = name;
                        }
                        Tok::RBracket => {
                            self.bump();
                            break;
                        }
                        Tok::Comma | Tok::Semi => {
                            self.bump();
                        }
                        Tok::Tilde => {
                            self.bump();
                        }
                        _ => return Err(self.err("bad multi-assign target list")),
                    }
                }
                self.expect(&Tok::Eq, "'=' after output list")?;
                let rhs = self.parse_expr()?;
                let suppress = self.at(&Tok::Semi);
                return Ok(Stmt::MultiAssign(targets, rhs, suppress));
            }
        }
        // expression or assignment
        let expr = self.parse_expr()?;
        if self.at(&Tok::Eq) {
            self.bump();
            let target = expr_to_target(&expr)
                .ok_or_else(|| self.err("unsupported assignment target"))?;
            let rhs = self.parse_expr()?;
            let suppress = self.at(&Tok::Semi);
            return Ok(Stmt::Assign(target, rhs, suppress));
        }
        let suppress = self.at(&Tok::Semi);
        Ok(Stmt::Expr(expr, suppress))
    }

    /// If tokens are `[ ident (, ident)* ] =`, return the names.
    fn try_multi_assign_lookahead(&self) -> Option<Vec<String>> {
        let mut i = self.pos + 1;
        let mut names = Vec::new();
        loop {
            match &self.toks.get(i.min(self.toks.len() - 1))?.tok {
                Tok::Ident(s) => {
                    names.push(s.clone());
                    i += 1;
                }
                Tok::Tilde => {
                    names.push("~".into());
                    i += 1;
                }
                Tok::Comma | Tok::Newline | Tok::Semi => {
                    i += 1;
                }
                Tok::RBracket => {
                    i += 1;
                    break;
                }
                _ => return None,
            }
            if i > self.toks.len() {
                return None;
            }
        }
        match &self.toks.get(i.min(self.toks.len() - 1))?.tok {
            Tok::Eq if !names.is_empty() => Some(names),
            _ => None,
        }
    }

    fn parse_if(&mut self) -> PResult<Stmt> {
        self.bump(); // if
        let mut branches: Vec<(Option<Expr>, Vec<Stmt>)> = Vec::new();
        let cond = self.parse_expr()?;
        self.skip_seps();
        let (body, ender) = self.parse_block(&[])?;
        branches.push((Some(cond), body));
        let mut ender = ender;
        loop {
            match ender.as_deref() {
                Some("elseif") => {
                    self.bump();
                    let c = self.parse_expr()?;
                    self.skip_seps();
                    let (b, e) = self.parse_block(&[])?;
                    branches.push((Some(c), b));
                    ender = e;
                }
                Some("else") => {
                    self.bump();
                    self.skip_seps();
                    let (b, e) = self.parse_block(&[])?;
                    branches.push((None, b));
                    ender = e;
                    break;
                }
                _ => break,
            }
        }
        match ender.as_deref() {
            Some("end") | Some("endfor") | Some("endwhile") | Some("endfunction") => {
                self.bump();
            }
            _ => return Err(self.err("expected 'end' for if block")),
        }
        Ok(Stmt::If(branches))
    }

    fn parse_for(&mut self) -> PResult<Stmt> {
        self.bump(); // for
        if self.at(&Tok::LBracket) {
            return Err(self.err("for loop over cell/row unpacking is not supported yet"));
        }
        let var = match self.bump() {
            Tok::Ident(s) => s,
            _ => return Err(self.err("expected loop variable after 'for'")),
        };
        self.expect(&Tok::Eq, "'=' in for statement")?;
        let range = self.parse_expr()?;
        self.skip_seps();
        let (body, ender) = self.parse_block(&[])?;
        match ender.as_deref() {
            Some("end") | Some("endfor") => {
                self.bump();
            }
            _ => return Err(self.err("expected 'end' for for block")),
        }
        Ok(Stmt::For(var, range, body))
    }

    fn parse_while(&mut self) -> PResult<Stmt> {
        self.bump(); // while
        let cond = self.parse_expr()?;
        self.skip_seps();
        let (body, ender) = self.parse_block(&[])?;
        match ender.as_deref() {
            Some("end") | Some("endwhile") => {
                self.bump();
            }
            _ => return Err(self.err("expected 'end' for while block")),
        }
        Ok(Stmt::While(cond, body))
    }

    fn parse_function_def(&mut self) -> PResult<FuncDef> {
        self.bump(); // function
        let mut outs: Vec<String> = Vec::new();
        let name: String;
        if self.at(&Tok::LBracket) {
            self.bump();
            loop {
                self.skip_newlines();
                match self.peek().clone() {
                    Tok::Ident(s) => {
                        self.bump();
                        outs.push(s);
                    }
                    Tok::Tilde => {
                        self.bump();
                        outs.push("~".into());
                    }
                    Tok::Comma | Tok::Semi => {
                        self.bump();
                    }
                    Tok::RBracket => {
                        self.bump();
                        break;
                    }
                    _ => return Err(self.err("bad output list in function definition")),
                }
            }
            self.expect(&Tok::Eq, "'=' in function definition")?;
            name = match self.bump() {
                Tok::Ident(s) => s,
                _ => return Err(self.err("expected function name")),
            };
        } else {
            let first = match self.bump() {
                Tok::Ident(s) => s,
                _ => return Err(self.err("expected function name")),
            };
            if self.at(&Tok::Eq) {
                self.bump();
                outs.push(first);
                name = match self.bump() {
                    Tok::Ident(s) => s,
                    _ => return Err(self.err("expected function name")),
                };
            } else {
                name = first;
            }
        }
        let mut ins: Vec<String> = Vec::new();
        if self.at(&Tok::LParen) {
            self.bump();
            loop {
                self.skip_newlines();
                match self.peek().clone() {
                    Tok::Ident(s) => {
                        self.bump();
                        ins.push(s);
                    }
                    Tok::Tilde => {
                        self.bump();
                        ins.push("~".into());
                    }
                    Tok::Comma | Tok::Semi => {
                        self.bump();
                    }
                    Tok::RParen => {
                        self.bump();
                        break;
                    }
                    _ => return Err(self.err("bad input list in function definition")),
                }
            }
        }
        self.skip_seps();
        let (body, ender) = self.parse_block(&[])?;
        match ender.as_deref() {
            Some("end") | Some("endfunction") => {
                self.bump();
            }
            _ => return Err(self.err("expected 'end' for function definition")),
        }
        Ok(FuncDef { name, outs, ins, body })
    }

    // ---- expressions (precedence climbing, low -> high) ----

    pub fn parse_expr(&mut self) -> PResult<Expr> {
        self.parse_or2()
    }

    fn parse_or2(&mut self) -> PResult<Expr> {
        let mut lhs = self.parse_and2()?;
        while self.at(&Tok::Or2) {
            self.bump();
            let rhs = self.parse_and2()?;
            lhs = Expr::Binary(BinOp::Or2, Box::new(lhs), Box::new(rhs));
        }
        Ok(lhs)
    }

    fn parse_and2(&mut self) -> PResult<Expr> {
        let mut lhs = self.parse_bitor()?;
        while self.at(&Tok::And2) {
            self.bump();
            let rhs = self.parse_bitor()?;
            lhs = Expr::Binary(BinOp::And2, Box::new(lhs), Box::new(rhs));
        }
        Ok(lhs)
    }

    fn parse_bitor(&mut self) -> PResult<Expr> {
        let mut lhs = self.parse_bitand()?;
        while self.at(&Tok::Pipe) {
            self.bump();
            let rhs = self.parse_bitand()?;
            lhs = Expr::Binary(BinOp::Or, Box::new(lhs), Box::new(rhs));
        }
        Ok(lhs)
    }

    fn parse_bitand(&mut self) -> PResult<Expr> {
        let mut lhs = self.parse_cmp()?;
        while self.at(&Tok::Amp) {
            self.bump();
            let rhs = self.parse_cmp()?;
            lhs = Expr::Binary(BinOp::And, Box::new(lhs), Box::new(rhs));
        }
        Ok(lhs)
    }

    fn parse_cmp(&mut self) -> PResult<Expr> {
        let mut lhs = self.parse_range()?;
        loop {
            let op = match self.peek() {
                Tok::EqEq => BinOp::Eq,
                Tok::Ne => BinOp::Ne,
                Tok::Lt => BinOp::Lt,
                Tok::Le => BinOp::Le,
                Tok::Gt => BinOp::Gt,
                Tok::Ge => BinOp::Ge,
                _ => break,
            };
            self.bump();
            let rhs = self.parse_range()?;
            lhs = Expr::Binary(op, Box::new(lhs), Box::new(rhs));
        }
        Ok(lhs)
    }

    fn parse_range(&mut self) -> PResult<Expr> {
        let lo = self.parse_add()?;
        if self.at(&Tok::Colon) {
            self.bump();
            let mid = self.parse_add()?;
            if self.at(&Tok::Colon) {
                self.bump();
                let hi = self.parse_add()?;
                return Ok(Expr::Range(Box::new(lo), Some(Box::new(mid)), Box::new(hi)));
            }
            return Ok(Expr::Range(Box::new(lo), None, Box::new(mid)));
        }
        Ok(lo)
    }

    /// In a matrix literal, `1 -2` is the two elements `1`, `-2`
    /// while `1-2` and `1 - 2` are the subtraction. True when the
    /// pending +/- starts a new element instead of a binary op.
    fn matrix_element_break(&self) -> bool {
        if self.matrix_depth == 0 {
            return false;
        }
        match self.peek() {
            Tok::Plus | Tok::Minus => {
                self.peek_tok().space_before && !self.peek_at_tok(1).space_before
            }
            _ => false,
        }
    }

    fn parse_add(&mut self) -> PResult<Expr> {
        let mut lhs = self.parse_mul()?;
        loop {
            if self.matrix_element_break() {
                break;
            }
            let op = match self.peek() {
                Tok::Plus => BinOp::Add,
                Tok::Minus => BinOp::Sub,
                _ => break,
            };
            self.bump();
            let rhs = self.parse_mul()?;
            lhs = Expr::Binary(op, Box::new(lhs), Box::new(rhs));
        }
        Ok(lhs)
    }

    fn parse_mul(&mut self) -> PResult<Expr> {
        let mut lhs = self.parse_unary()?;
        loop {
            let op = match self.peek() {
                Tok::Star => BinOp::Mul,
                Tok::Slash => BinOp::Div,
                Tok::Backslash => BinOp::MlDiv,
                Tok::DotStar => BinOp::EMul,
                Tok::DotSlash => BinOp::EDiv,
                Tok::DotBackslash => BinOp::EMlDiv,
                _ => break,
            };
            self.bump();
            let rhs = self.parse_unary()?;
            lhs = Expr::Binary(op, Box::new(lhs), Box::new(rhs));
        }
        Ok(lhs)
    }

    fn parse_unary(&mut self) -> PResult<Expr> {
        match self.peek() {
            Tok::Minus => {
                self.bump();
                let e = self.parse_unary()?;
                Ok(Expr::Unary(UnOp::Neg, Box::new(e)))
            }
            Tok::Plus => {
                self.bump();
                let e = self.parse_unary()?;
                Ok(Expr::Unary(UnOp::Pos, Box::new(e)))
            }
            Tok::Tilde => {
                self.bump();
                let e = self.parse_unary()?;
                Ok(Expr::Unary(UnOp::Not, Box::new(e)))
            }
            _ => self.parse_pow(),
        }
    }

    fn parse_pow(&mut self) -> PResult<Expr> {
        let lhs = self.parse_postfix()?;
        let op = match self.peek() {
            Tok::Caret => Some(BinOp::Pow),
            Tok::DotCaret => Some(BinOp::EPow),
            _ => None,
        };
        if let Some(op) = op {
            self.bump();
            let rhs = self.parse_unary()?;
            return Ok(Expr::Binary(op, Box::new(lhs), Box::new(rhs)));
        }
        Ok(lhs)
    }

    fn parse_postfix(&mut self) -> PResult<Expr> {
        let mut e = self.parse_primary()?;
        loop {
            match self.peek().clone() {
                Tok::Dot => {
                    self.bump();
                    match self.bump() {
                        Tok::Ident(name) => {
                            e = Expr::Field(Box::new(e), name);
                        }
                        _ => return Err(self.err("expected field name after '.'")),
                    }
                }
                Tok::LParen => {
                    self.bump();
                    let args = self.parse_index_args(Tok::RParen)?;
                    e = Expr::Index(Box::new(e), args, false);
                }
                Tok::LBrace => {
                    self.bump();
                    let args = self.parse_index_args(Tok::RBrace)?;
                    e = Expr::Index(Box::new(e), args, true);
                }
                Tok::Quote => {
                    self.bump();
                    e = Expr::Transpose(Box::new(e));
                }
                _ => break,
            }
        }
        Ok(e)
    }

    fn parse_index_args(&mut self, closer: Tok) -> PResult<Vec<IndexArg>> {
        let mut args = Vec::new();
        self.skip_newlines_in_index();
        if self.at(&closer) {
            self.bump();
            return Ok(args);
        }
        loop {
            if self.at(&Tok::Colon) {
                // bare ':' as the whole argument (but `1:` is not
                // valid MATLAB indexing anyway)
                self.bump();
                args.push(IndexArg::All);
            } else {
                let e = self.parse_expr()?;
                args.push(IndexArg::Expr(e));
            }
            self.skip_newlines_in_index();
            if self.eat(&Tok::Comma) || self.eat(&Tok::Semi) {
                self.skip_newlines_in_index();
                continue;
            }
            if self.at(&closer) {
                self.bump();
                break;
            }
            return Err(self.err("expected ',', ':' or closing bracket in index"));
        }
        Ok(args)
    }

    fn skip_newlines_in_index(&mut self) {
        while matches!(self.peek(), Tok::Newline) {
            self.bump();
        }
    }

    fn parse_primary(&mut self) -> PResult<Expr> {
        match self.peek().clone() {
            Tok::Newline => {
                // Continuation after a binary operator / opening
                // bracket: `[1 +\n2]`, `f(1,\n2)` element contexts
                // that legally span lines.
                self.bump();
                self.parse_primary()
            }
            Tok::Num(v) => {
                self.bump();
                Ok(Expr::Num(v))
            }
            Tok::Str(s) => {
                self.bump();
                Ok(Expr::Str(s))
            }
            Tok::Ident(name) => {
                self.bump();
                if name == "end" {
                    Ok(Expr::End)
                } else {
                    Ok(Expr::Var(name))
                }
            }
            Tok::LParen => {
                self.bump();
                self.skip_newlines_in_index();
                let e = self.parse_expr()?;
                self.skip_newlines_in_index();
                self.expect(&Tok::RParen, "')'")?;
                Ok(e)
            }
            Tok::LBracket => {
                self.bump();
                self.matrix_depth += 1;
                let r = self.parse_matrix_rows();
                self.matrix_depth -= 1;
                let rows = r?;
                Ok(Expr::MatrixLit(rows))
            }
            Tok::LBrace => {
                self.bump();
                self.matrix_depth += 1;
                let r = self.parse_cell_rows();
                self.matrix_depth -= 1;
                let rows = r?;
                Ok(Expr::CellLit(rows))
            }
            _ => Err(self.err("expected expression")),
        }
    }

    /// `[ ... ]` body: rows separated by `;` or newline, elements
    /// by comma or juxtaposition.
    fn parse_matrix_rows(&mut self) -> PResult<Vec<Vec<Expr>>> {
        let mut rows: Vec<Vec<Expr>> = Vec::new();
        let mut cur: Vec<Expr> = Vec::new();
        loop {
            match self.peek().clone() {
                Tok::RBracket => {
                    self.bump();
                    break;
                }
                Tok::Semi | Tok::Newline => {
                    self.bump();
                    if !cur.is_empty() || !rows.is_empty() {
                        rows.push(std::mem::take(&mut cur));
                    }
                }
                Tok::Comma => {
                    self.bump();
                }
                Tok::Eof => return Err(self.err("unterminated '['")),
                _ => {
                    let e = self.parse_expr()?;
                    cur.push(e);
                }
            }
        }
        if !cur.is_empty() {
            rows.push(cur);
        }
        Ok(rows)
    }

    fn parse_cell_rows(&mut self) -> PResult<Vec<Vec<Expr>>> {
        let mut rows: Vec<Vec<Expr>> = Vec::new();
        let mut cur: Vec<Expr> = Vec::new();
        loop {
            match self.peek().clone() {
                Tok::RBrace => {
                    self.bump();
                    break;
                }
                Tok::Semi | Tok::Newline => {
                    self.bump();
                    if !cur.is_empty() || !rows.is_empty() {
                        rows.push(std::mem::take(&mut cur));
                    }
                }
                Tok::Comma => {
                    self.bump();
                }
                Tok::Eof => return Err(self.err("unterminated '{'")),
                _ => {
                    let e = self.parse_expr()?;
                    cur.push(e);
                }
            }
        }
        if !cur.is_empty() {
            rows.push(cur);
        }
        Ok(rows)
    }
}

fn expr_to_target(e: &Expr) -> Option<AssignTarget> {
    match e {
        Expr::Var(name) => Some(AssignTarget::Var(name.clone())),
        Expr::Index(base, args, braces) => match &**base {
            Expr::Var(name) => Some(AssignTarget::Index {
                name: name.clone(),
                args: args.clone(),
                braces: *braces,
            }),
            _ => None,
        },
        Expr::Field(base, name) => {
            let inner = expr_to_target(base)?;
            Some(AssignTarget::Field(Box::new(inner), name.clone()))
        }
        _ => None,
    }
}

/// Parse a whole source text into statements.
pub fn parse_source(src: &str) -> PResult<Vec<Stmt>> {
    let toks = crate::lexer::lex(src)?;
    let mut p = Parser::new(toks);
    p.parse_program()
}
