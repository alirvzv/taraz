//! Tree-walking evaluator.
//!
//! A `Session` owns the function table and RNG state; a `Ctx`
//! borrows a variable map (globals for scripts/REPL, fresh map
//! per function call) plus the output sink. Echo behaviour
//! matches the reference Python implementation: bare
//! expression statements print their value; assignments never
//! echo.

use std::collections::HashMap;

use crate::ast::*;
use crate::builtins;
use crate::parser;
use crate::value::{disp_value, Cell, Matrix, Value};

pub struct Session {
    pub funcs: HashMap<String, FuncDef>,
    rng: u64,
}

impl Session {
    pub fn new() -> Session {
        Session {
            funcs: HashMap::new(),
            // Fixed seed: deterministic `rand` until seeded
            // compatibility is a Milestone-2 concern.
            rng: 0x853c49e6748fea9b,
        }
    }

    /// Parse and execute `src` against `vars`, appending output
    /// lines (disp/fprintf/echo) to `out`.
    pub fn run(
        &mut self,
        src: &str,
        vars: &mut HashMap<String, Value>,
        out: &mut Vec<String>,
    ) -> Result<(), String> {
        let stmts = parser::parse_source(src)?;
        // Hoist top-level function definitions (MATLAB scripts
        // may call local functions defined later in the file).
        for s in &stmts {
            if let Stmt::Function(f) = s {
                self.funcs.insert(f.name.clone(), f.clone());
            }
        }
        let mut ctx = Ctx {
            session: self,
            vars,
            out,
            depth: 0,
            nargin: None,
            nargout: None,
        };
        ctx.exec_block(&stmts)?;
        Ok(())
    }
}

impl Default for Session {
    fn default() -> Session {
        Session::new()
    }
}

#[derive(Clone, Copy, PartialEq)]
enum Flow {
    Normal,
    Return,
    Break,
    Continue,
}

struct Ctx<'a> {
    session: &'a mut Session,
    vars: &'a mut HashMap<String, Value>,
    out: &'a mut Vec<String>,
    depth: usize,
    nargin: Option<usize>,
    nargout: Option<usize>,
}

const MAX_DEPTH: usize = 200;
const MAX_WHILE_ITERS: usize = 10_000_000;
const MAX_RANGE_LEN: usize = 100_000_000;

impl<'a> Ctx<'a> {
    // ---- statements ----

    fn exec_block(&mut self, stmts: &[Stmt]) -> Result<Flow, String> {
        for s in stmts {
            let f = self.exec_stmt(s)?;
            if f != Flow::Normal {
                return Ok(f);
            }
        }
        Ok(Flow::Normal)
    }

    fn exec_stmt(&mut self, stmt: &Stmt) -> Result<Flow, String> {
        match stmt {
            Stmt::Expr(e, suppress) => {
                let v = self.eval(e)?;
                if !suppress && !matches!(v, Value::Empty) {
                    self.out.push(disp_value(&v));
                }
                Ok(Flow::Normal)
            }
            Stmt::Assign(target, rhs, _suppress) => {
                let v = self.eval(rhs)?;
                self.assign_target(target, v)?;
                Ok(Flow::Normal)
            }
            Stmt::MultiAssign(targets, rhs, _suppress) => {
                let vals = self.eval_multi(rhs, targets.len())?;
                for (name, v) in targets.iter().zip(vals) {
                    if name != "~" {
                        self.vars.insert(name.clone(), v);
                    }
                }
                Ok(Flow::Normal)
            }
            Stmt::If(branches) => {
                for (cond, body) in branches {
                    match cond {
                        None => return self.exec_block(body),
                        Some(c) => {
                            let v = self.eval(c)?;
                            if self.truthy(&v)? {
                                return self.exec_block(body);
                            }
                        }
                    }
                }
                Ok(Flow::Normal)
            }
            Stmt::For(var, range_expr, body) => {
                let v = self.eval(range_expr)?;
                let m = match &v {
                    Value::Matrix(m) => m.clone(),
                    Value::Empty => Matrix::empty(),
                    _ => return Err("for: range must be numeric".into()),
                };
                for j in 0..m.cols {
                    let mut col = Matrix::zeros(m.rows, 1);
                    for r in 0..m.rows {
                        col.set(r, 0, m.get(r, j));
                    }
                    self.vars.insert(var.clone(), Value::Matrix(col));
                    match self.exec_block(body)? {
                        Flow::Normal | Flow::Continue => {}
                        Flow::Break => break,
                        Flow::Return => return Ok(Flow::Return),
                    }
                }
                Ok(Flow::Normal)
            }
            Stmt::While(cond, body) => {
                let mut iters = 0usize;
                loop {
                    let v = self.eval(cond)?;
                    if !self.truthy(&v)? {
                        break;
                    }
                    iters += 1;
                    if iters > MAX_WHILE_ITERS {
                        return Err("while: iteration limit exceeded".into());
                    }
                    match self.exec_block(body)? {
                        Flow::Normal | Flow::Continue => {}
                        Flow::Break => break,
                        Flow::Return => return Ok(Flow::Return),
                    }
                }
                Ok(Flow::Normal)
            }
            Stmt::Function(def) => {
                self.session.funcs.insert(def.name.clone(), def.clone());
                Ok(Flow::Normal)
            }
            Stmt::Return => Ok(Flow::Return),
            Stmt::Break => Ok(Flow::Break),
            Stmt::Continue => Ok(Flow::Continue),
        }
    }

    fn truthy(&self, v: &Value) -> Result<bool, String> {
        match v {
            Value::Matrix(m) | Value::Logical(m) => {
                Ok(m.numel() > 0 && m.data.iter().all(|&x| x != 0.0))
            }
            Value::Empty => Ok(false),
            Value::Str(_) => Err("string used as condition".into()),
            _ => Err("non-numeric condition".into()),
        }
    }

    // ---- assignment ----

    fn assign_target(&mut self, t: &AssignTarget, value: Value) -> Result<(), String> {
        match t {
            AssignTarget::Var(name) => {
                self.vars.insert(name.clone(), value);
                Ok(())
            }
            AssignTarget::Index { name, args, braces } => {
                self.assign_index(name, args, *braces, value)
            }
            AssignTarget::Field(inner, field) => {
                let container = self.eval_target_value(inner)?;
                let new_container = match container {
                    Value::Struct(mut fields) => {
                        if let Some(slot) = fields.iter_mut().find(|(n, _)| n == field) {
                            slot.1 = value;
                        } else {
                            fields.push((field.clone(), value));
                        }
                        Value::Struct(fields)
                    }
                    Value::Empty => Value::Struct(vec![(field.clone(), value)]),
                    _ => return Err("field assignment on non-struct value".into()),
                };
                self.assign_target(inner, new_container)
            }
        }
    }

    fn eval_target_value(&mut self, t: &AssignTarget) -> Result<Value, String> {
        match t {
            AssignTarget::Var(name) => Ok(self
                .vars
                .get(name)
                .cloned()
                .unwrap_or(Value::Empty)),
            AssignTarget::Index { name, args, braces } => {
                let e = Expr::Index(Box::new(Expr::Var(name.clone())), args.clone(), *braces);
                self.eval(&e)
            }
            AssignTarget::Field(inner, field) => {
                let base = self.eval_target_value(inner)?;
                match base {
                    Value::Struct(fields) => fields
                        .iter()
                        .find(|(n, _)| n == field)
                        .map(|(_, v)| v.clone())
                        .ok_or_else(|| format!("no field '{}'", field)),
                    _ => Err("field access on non-struct".into()),
                }
            }
        }
    }

    fn assign_index(
        &mut self,
        name: &str,
        args: &[IndexArg],
        braces: bool,
        value: Value,
    ) -> Result<(), String> {
        let base = self
            .vars
            .get(name)
            .cloned()
            .ok_or_else(|| format!("undefined variable '{}'", name))?;
        if braces {
            return self.assign_cell(name, base, args, value);
        }
        // Logical arrays being assigned keep their class when the
        // assigned value is logical (`left(j) = false`); the
        // working copy is a plain double matrix either way.
        let was_logical = matches!(base, Value::Logical(_));
        let base = match base {
            Value::Logical(m) => Value::Matrix(m),
            other => other,
        };
        match base {
            Value::Matrix(mut m) => {
                let rows = m.rows;
                let cols = m.cols;
                let numel = m.numel();
                if args.len() == 1 {
                    let sel = self.resolve_sel(&args[0], numel)?;
                    let positions: Vec<usize> = sel.idx.clone();
                    self.fill_positions(&mut m, &positions, &value, rows)?;
                } else if args.len() == 2 {
                    let rsel = self.resolve_sel(&args[0], rows)?;
                    let csel = self.resolve_sel(&args[1], cols)?;
                    let mut positions = Vec::with_capacity(rsel.idx.len() * csel.idx.len());
                    for &c in &csel.idx {
                        for &r in &rsel.idx {
                            positions.push(c * rows + r);
                        }
                    }
                    self.fill_positions(&mut m, &positions, &value, rows)?;
                } else {
                    return Err(format!(
                        "indexed assignment with {} indices not supported yet",
                        args.len()
                    ));
                }
                let store = if was_logical && matches!(value, Value::Logical(_)) {
                    Value::Logical(m)
                } else {
                    Value::Matrix(m)
                };
                self.vars.insert(name.to_string(), store);
                Ok(())
            }
            Value::Str(_) => Err("string indexed assignment not supported yet".into()),
            _ => Err("indexed assignment on non-matrix".into()),
        }
    }

    fn fill_positions(
        &self,
        m: &mut Matrix,
        positions: &[usize],
        value: &Value,
        _rows: usize,
    ) -> Result<(), String> {
        match value {
            Value::Matrix(vm) | Value::Logical(vm) => {
                if vm.numel() == 1 {
                    let x = vm.as_scalar();
                    for &p in positions {
                        m.data[p] = x;
                    }
                    Ok(())
                } else if vm.numel() == positions.len() {
                    for (k, &p) in positions.iter().enumerate() {
                        m.data[p] = vm.data[k];
                    }
                    Ok(())
                } else {
                    Err("assignment size mismatch".into())
                }
            }
            Value::Empty => Err("cannot assign [] into a matrix selection".into()),
            _ => Err("numeric value required for matrix assignment".into()),
        }
    }

    fn assign_cell(
        &mut self,
        name: &str,
        base: Value,
        args: &[IndexArg],
        value: Value,
    ) -> Result<(), String> {
        let mut cell = match base {
            Value::Cell(c) => c,
            Value::Empty => Cell { rows: 0, cols: 0, items: Vec::new() },
            _ => return Err("cell assignment on non-cell value".into()),
        };
        // Resolve target cell coordinates (1-based in the arg).
        let (tr, tc) = if args.len() == 1 {
            let sel = self.resolve_sel_grow(&args[0], cell.numel())?;
            if sel.len() != 1 {
                return Err("cell assignment selection must be a single cell".into());
            }
            let lin = sel[0]; // 0-based linear
            if cell.rows == 0 {
                (0, 0)
            } else {
                (lin % cell.rows, lin / cell.rows)
            }
        } else if args.len() == 2 {
            let rs = self.resolve_sel_grow(&args[0], cell.rows)?;
            let cs = self.resolve_sel_grow(&args[1], cell.cols)?;
            if rs.len() != 1 || cs.len() != 1 {
                return Err("cell assignment selection must be a single cell".into());
            }
            (rs[0], cs[0])
        } else {
            return Err("cell assignment with >2 indices not supported yet".into());
        };
        // Grow (Octave-lenient) so (tr, tc) fits.
        let need_r = tr + 1;
        let need_c = tc + 1;
        if need_r > cell.rows || need_c > cell.cols {
            let nr = cell.rows.max(need_r);
            let nc = cell.cols.max(need_c);
            if cell.rows == 0 {
                cell.rows = nr.max(1);
                cell.cols = nc.max(1);
                cell.items = vec![Value::Empty; cell.rows * cell.cols];
            } else {
                let mut items = vec![Value::Empty; nr * nc];
                for c in 0..cell.cols {
                    for r in 0..cell.rows {
                        items[c * nr + r] = cell.items[c * cell.rows + r].clone();
                    }
                }
                cell.rows = nr;
                cell.cols = nc;
                cell.items = items;
            }
        }
        let at = tc * cell.rows + tr;
        cell.items[at] = value;
        self.vars.insert(name.to_string(), Value::Cell(cell));
        Ok(())
    }

    // ---- calls ----

    fn eval_call_args(&mut self, args: &[IndexArg]) -> Result<Vec<Value>, String> {
        let mut vals = Vec::with_capacity(args.len());
        for a in args {
            match a {
                IndexArg::Expr(e) => vals.push(self.eval(e)?),
                IndexArg::All => return Err("':' is not a valid function argument".into()),
            }
        }
        Ok(vals)
    }

    fn eval_multi(&mut self, rhs: &Expr, nout: usize) -> Result<Vec<Value>, String> {
        match rhs {
            Expr::Index(base, args, braces) if !*braces => {
                if let Expr::Var(name) = &**base {
                    let name = name.clone();
                    if !self.vars.contains_key(&name) {
                        let argvals = self.eval_call_args(args)?;
                        let mut res = self.call_named(&name, argvals, nout)?;
                        res.truncate(nout);
                        while res.len() < nout {
                            res.push(Value::Empty);
                        }
                        return Ok(res);
                    }
                }
                Err("multi-output assignment requires a function call".into())
            }
            _ => Err("multi-output assignment requires a function call (M1)".into()),
        }
    }

    fn call_named(
        &mut self,
        name: &str,
        argvals: Vec<Value>,
        nout: usize,
    ) -> Result<Vec<Value>, String> {
        // Intercepts for builtins that need interpreter state.
        match name {
            "clear" => {
                if argvals.is_empty() {
                    self.vars.clear();
                } else {
                    for a in &argvals {
                        if let Value::Str(s) = a {
                            self.vars.remove(s);
                        }
                    }
                }
                return Ok(vec![Value::Empty]);
            }
            "who" | "whos" => {
                let mut names: Vec<String> = self.vars.keys().cloned().collect();
                names.sort();
                self.out.push(names.join(" "));
                return Ok(vec![Value::Empty]);
            }
            "exist" => {
                let what = match argvals.first() {
                    Some(Value::Str(s)) => s.clone(),
                    _ => return Err("exist: string argument expected".into()),
                };
                let kind = match argvals.get(1) {
                    Some(Value::Str(s)) => s.as_str(),
                    _ => "",
                };
                let code = if kind == "var" {
                    if self.vars.contains_key(&what) { 1.0 } else { 0.0 }
                } else if self.vars.contains_key(&what) {
                    1.0
                } else if self.session.funcs.contains_key(&what) {
                    2.0
                } else if builtins::is_builtin(&what) {
                    5.0
                } else {
                    0.0
                };
                return Ok(vec![Value::scalar(code)]);
            }
            "nargin" => {
                if let Some(v) = argvals.first() {
                    if let Value::Str(s) = v {
                        let n = self
                            .session
                            .funcs
                            .get(s)
                            .map(|f| f.ins.len())
                            .ok_or_else(|| format!("nargin: unknown function '{}'", s))?;
                        return Ok(vec![Value::scalar(n as f64)]);
                    }
                }
                return Ok(vec![Value::scalar(
                    self.nargin.ok_or("nargin: only valid inside a function")? as f64,
                )]);
            }
            "nargout" => {
                if let Some(v) = argvals.first() {
                    if let Value::Str(s) = v {
                        let n = self
                            .session
                            .funcs
                            .get(s)
                            .map(|f| f.outs.len())
                            .ok_or_else(|| format!("nargout: unknown function '{}'", s))?;
                        return Ok(vec![Value::scalar(n as f64)]);
                    }
                }
                return Ok(vec![Value::scalar(
                    self.nargout.ok_or("nargout: only valid inside a function")? as f64,
                )]);
            }
            _ => {}
        }

        if let Some(f) = self.session.funcs.get(name).cloned() {
            if self.depth >= MAX_DEPTH {
                return Err(format!("call depth exceeded at '{}' (recursion?)", name));
            }
            let mut local: HashMap<String, Value> = HashMap::new();
            for (i, p) in f.ins.iter().enumerate() {
                if p != "~" {
                    let v = argvals.get(i).cloned().unwrap_or(Value::Empty);
                    local.insert(p.clone(), v);
                }
            }
            let nargin = Some(f.ins.len());
            let nargout = Some(f.outs.len());
            {
                let mut sub = Ctx {
                    session: &mut *self.session,
                    vars: &mut local,
                    out: &mut *self.out,
                    depth: self.depth + 1,
                    nargin,
                    nargout,
                };
                sub.exec_block(&f.body)?;
            }
            let mut res: Vec<Value> = Vec::with_capacity(f.outs.len());
            for o in &f.outs {
                if o == "~" {
                    res.push(Value::Empty);
                } else {
                    res.push(local.get(o).cloned().unwrap_or(Value::Empty));
                }
            }
            res.truncate(nout.max(1));
            while res.len() < nout.max(1) {
                res.push(Value::Empty);
            }
            Ok(res)
        } else if builtins::is_builtin(name) {
            builtins::call(name, argvals, nout, &mut self.session.rng, self.out)
        } else {
            Err(format!("undefined function or variable '{}'", name))
        }
    }

    // ---- expressions ----

    fn eval(&mut self, e: &Expr) -> Result<Value, String> {
        match e {
            Expr::Num(x) => Ok(Value::scalar(*x)),
            Expr::Str(s) => Ok(Value::Str(s.clone())),
            Expr::End => Err("'end' used outside of indexing".into()),
            Expr::Var(name) => {
                if let Some(v) = self.vars.get(name) {
                    return Ok(v.clone());
                }
                match name.as_str() {
                    "pi" => Ok(Value::scalar(std::f64::consts::PI)),
                    "eps" => Ok(Value::scalar(f64::EPSILON)),
                    "true" => Ok(Value::Logical(Matrix::scalar(1.0))),
                    "false" => Ok(Value::Logical(Matrix::scalar(0.0))),
                    "inf" | "Inf" | "INF" => Ok(Value::scalar(f64::INFINITY)),
                    "nan" | "NaN" | "NAN" => Ok(Value::scalar(f64::NAN)),
                    _ => Err(format!("undefined variable '{}'", name)),
                }
            }
            Expr::Unary(op, inner) => {
                let v = self.eval(inner)?;
                let was_logical = matches!(v, Value::Logical(_));
                let m = to_num_matrix(&v)?;
                let out = match op {
                    UnOp::Neg => {
                        return Ok(Value::Matrix(Matrix::new(
                            m.rows,
                            m.cols,
                            m.data.iter().map(|x| -x).collect(),
                        )))
                    }
                    UnOp::Pos => m,
                    UnOp::Not => Matrix::new(
                        m.rows,
                        m.cols,
                        m.data.iter().map(|&x| if x == 0.0 { 1.0 } else { 0.0 }).collect(),
                    ),
                };
                if *op == UnOp::Not && was_logical {
                    Ok(Value::Logical(out))
                } else {
                    Ok(Value::Matrix(out))
                }
            }
            Expr::Binary(op, l, r) => self.eval_binary(*op, l, r),
            Expr::Range(lo, step, hi) => self.eval_range(lo, step.as_deref(), hi),
            Expr::MatrixLit(rows) => self.eval_matrix_lit(rows),
            Expr::CellLit(rows) => self.eval_cell_lit(rows),
            Expr::Transpose(inner) => {
                let v = self.eval(inner)?;
                match v {
                    Value::Matrix(m) => Ok(Value::Matrix(m.transpose())),
                    Value::Logical(m) => Ok(Value::Logical(m.transpose())),
                    Value::Str(_) => Ok(v),
                    Value::Cell(c) => {
                        let mut items = vec![Value::Empty; c.numel()];
                        for cc in 0..c.cols {
                            for rr in 0..c.rows {
                                items[rr * c.cols + cc] = c.items[cc * c.rows + rr].clone();
                            }
                        }
                        Ok(Value::Cell(Cell { rows: c.cols, cols: c.rows, items }))
                    }
                    _ => Err("transpose of non-numeric value".into()),
                }
            }
            Expr::Field(base, field) => {
                let v = self.eval(base)?;
                match v {
                    Value::Struct(fields) => fields
                        .iter()
                        .find(|(n, _)| n == field)
                        .map(|(_, val)| val.clone())
                        .ok_or_else(|| format!("struct has no field '{}'", field)),
                    _ => Err(format!("cannot access field '{}' of {}", field, v.class_name())),
                }
            }
            Expr::Index(base, args, braces) => self.eval_index(base, args, *braces),
        }
    }

    fn eval_binary(&mut self, op: BinOp, l: &Expr, r: &Expr) -> Result<Value, String> {
        match op {
            BinOp::And2 => {
                let lv = self.eval(l)?;
                if !self.truthy(&lv)? {
                    return Ok(Value::scalar(0.0));
                }
                let rv = self.eval(r)?;
                return Ok(Value::scalar(if self.truthy(&rv)? { 1.0 } else { 0.0 }));
            }
            BinOp::Or2 => {
                let lv = self.eval(l)?;
                if self.truthy(&lv)? {
                    return Ok(Value::scalar(1.0));
                }
                let rv = self.eval(r)?;
                return Ok(Value::scalar(if self.truthy(&rv)? { 1.0 } else { 0.0 }));
            }
            _ => {}
        }
        let lv = self.eval(l)?;
        let rv = self.eval(r)?;
        let a = to_num_matrix(&lv)?;
        let b = to_num_matrix(&rv)?;
        let scalar_bin = |f: &dyn Fn(f64, f64) -> f64| -> Result<Value, String> {
            Ok(Value::Matrix(broadcast(&a, &b, f)?))
        };
        let scalar_bin_logical = |f: &dyn Fn(f64, f64) -> f64| -> Result<Value, String> {
            Ok(Value::Logical(broadcast(&a, &b, f)?))
        };
        let either_logical =
            matches!(lv, Value::Logical(_)) || matches!(rv, Value::Logical(_));
        match op {
            BinOp::Add => scalar_bin(&|x, y| x + y),
            BinOp::Sub => scalar_bin(&|x, y| x - y),
            BinOp::EMul => scalar_bin(&|x, y| x * y),
            BinOp::EDiv => scalar_bin(&|x, y| x / y),
            BinOp::EMlDiv => scalar_bin(&|x, y| y / x),
            BinOp::EPow => scalar_bin(&|x, y| x.powf(y)),
            BinOp::Eq => scalar_bin_logical(&|x, y| if x == y { 1.0 } else { 0.0 }),
            BinOp::Ne => scalar_bin_logical(&|x, y| if x != y { 1.0 } else { 0.0 }),
            BinOp::Lt => scalar_bin_logical(&|x, y| if x < y { 1.0 } else { 0.0 }),
            BinOp::Le => scalar_bin_logical(&|x, y| if x <= y { 1.0 } else { 0.0 }),
            BinOp::Gt => scalar_bin_logical(&|x, y| if x > y { 1.0 } else { 0.0 }),
            BinOp::Ge => scalar_bin_logical(&|x, y| if x >= y { 1.0 } else { 0.0 }),
            BinOp::And => {
                if either_logical {
                    scalar_bin_logical(&|x, y| if x != 0.0 && y != 0.0 { 1.0 } else { 0.0 })
                } else {
                    scalar_bin(&|x, y| if x != 0.0 && y != 0.0 { 1.0 } else { 0.0 })
                }
            }
            BinOp::Or => {
                if either_logical {
                    scalar_bin_logical(&|x, y| if x != 0.0 || y != 0.0 { 1.0 } else { 0.0 })
                } else {
                    scalar_bin(&|x, y| if x != 0.0 || y != 0.0 { 1.0 } else { 0.0 })
                }
            }
            BinOp::Mul => {
                if a.numel() == 1 || b.numel() == 1 {
                    return scalar_bin(&|x, y| x * y);
                }
                if a.cols != b.rows {
                    return Err("matrix dimensions must agree for '*'".into());
                }
                let mut out = Matrix::zeros(a.rows, b.cols);
                for i in 0..a.rows {
                    for k in 0..a.cols {
                        let aik = a.get(i, k);
                        if aik != 0.0 {
                            for j in 0..b.cols {
                                let v = out.get(i, j) + aik * b.get(k, j);
                                out.set(i, j, v);
                            }
                        }
                    }
                }
                Ok(Value::Matrix(out))
            }
            BinOp::Div => {
                if b.numel() == 1 {
                    let d = b.as_scalar();
                    return Ok(Value::Matrix(Matrix::new(
                        a.rows,
                        a.cols,
                        a.data.iter().map(|x| x / d).collect(),
                    )));
                }
                if a.numel() == 1 && b.rows == b.cols {
                    let inv = b.inverse()?;
                    let s = a.as_scalar();
                    return Ok(Value::Matrix(Matrix::new(
                        inv.rows,
                        inv.cols,
                        inv.data.iter().map(|x| x * s).collect(),
                    )));
                }
                if b.rows == b.cols && a.rows == b.rows {
                    let x = b.transpose().solve(&a.transpose())?;
                    return Ok(Value::Matrix(x.transpose()));
                }
                Err("mrdivide: non-square operands not supported yet".into())
            }
            BinOp::MlDiv => {
                if a.numel() == 1 {
                    let d = a.as_scalar();
                    return Ok(Value::Matrix(Matrix::new(
                        b.rows,
                        b.cols,
                        b.data.iter().map(|x| x / d).collect(),
                    )));
                }
                Ok(Value::Matrix(a.solve(&b)?))
            }
            BinOp::Pow => {
                if a.is_scalar() && b.is_scalar() {
                    return Ok(Value::scalar(a.as_scalar().powf(b.as_scalar())));
                }
                if a.rows == a.cols && b.is_scalar() {
                    let e = b.as_scalar();
                    if e == e.trunc() && e.abs() < 1000.0 {
                        let mut n = e as i64;
                        let base = if n < 0 {
                            n = -n;
                            a.inverse()?
                        } else {
                            a.clone()
                        };
                        let mut out = Matrix::eye(a.rows);
                        for _ in 0..n {
                            out = matmul(&out, &base);
                        }
                        return Ok(Value::Matrix(out));
                    }
                    return Err("matrix power with non-integer exponent not supported yet".into());
                }
                Err("power: unsupported operand shapes".into())
            }
            BinOp::And2 | BinOp::Or2 => unreachable!(),
        }
    }

    fn eval_range(&mut self, lo: &Expr, step: Option<&Expr>, hi: &Expr) -> Result<Value, String> {
        let lo_v = self.eval(lo)?.as_f64().map_err(|_| "range bounds must be scalars".to_string())?;
        let hi_v = self.eval(hi)?.as_f64().map_err(|_| "range bounds must be scalars".to_string())?;
        let step_v = match step {
            Some(s) => self.eval(s)?.as_f64().map_err(|_| "range step must be a scalar".to_string())?,
            None => 1.0,
        };
        if step_v == 0.0 {
            return Err("range step cannot be zero".into());
        }
        let q = (hi_v - lo_v) / step_v;
        if q < 0.0 {
            return Ok(Value::Matrix(Matrix::new(1, 0, Vec::new())));
        }
        let n = (q + 1e-9).floor() as usize + 1;
        if n > MAX_RANGE_LEN {
            return Err("range too large".into());
        }
        let mut data: Vec<f64> = (0..n).map(|i| lo_v + i as f64 * step_v).collect();
        if let Some(last) = data.last_mut() {
            if (*last - hi_v).abs() <= 1e-9 * (1.0 + hi_v.abs()) {
                *last = hi_v;
            }
        }
        Ok(Value::Matrix(Matrix::new(1, n, data)))
    }

    fn eval_matrix_lit(&mut self, rows: &[Vec<Expr>]) -> Result<Value, String> {
        let mut out_matrows: Vec<Matrix> = Vec::new();
        for row in rows {
            if row.is_empty() {
                continue;
            }
            let mut elems: Vec<Matrix> = Vec::new();
            for e in row {
                let v = self.eval(e)?;
                match v {
                    Value::Matrix(m) | Value::Logical(m) => elems.push(m),
                    Value::Empty => elems.push(Matrix::empty()),
                    _ => return Err("string/cell in numeric matrix literal".into()),
                }
            }
            let target_rows = elems.iter().map(|m| m.rows).max().unwrap_or(0);
            let width: usize = elems.iter().map(|m| m.cols).sum();
            if target_rows == 0 {
                continue;
            }
            let mut rm = Matrix::zeros(target_rows, width);
            let mut c0 = 0usize;
            for e in &elems {
                if e.rows == 0 || e.cols == 0 {
                    continue;
                }
                if e.rows != target_rows && e.rows != 1 {
                    return Err("matrix literal: row dimension mismatch".into());
                }
                for cc in 0..e.cols {
                    for rr in 0..e.rows {
                        let dst_r = if e.rows == 1 { 0 } else { rr };
                        if e.rows == 1 {
                            for tr in 0..target_rows {
                                rm.set(tr, c0 + cc, e.get(0, cc));
                            }
                        } else {
                            rm.set(dst_r, c0 + cc, e.get(rr, cc));
                        }
                    }
                }
                c0 += e.cols;
            }
            out_matrows.push(rm);
        }
        if out_matrows.is_empty() {
            return Ok(Value::Empty);
        }
        let target_cols = out_matrows.iter().map(|m| m.cols).max().unwrap_or(0);
        let total_rows: usize = out_matrows.iter().map(|m| m.rows).sum();
        let mut out = Matrix::zeros(total_rows, target_cols);
        let mut r0 = 0usize;
        for rm in &out_matrows {
            if rm.cols != target_cols && rm.cols != 1 {
                return Err("matrix literal: column dimension mismatch".into());
            }
            for cc in 0..target_cols {
                let src_c = if rm.cols == 1 { 0 } else { cc };
                for rr in 0..rm.rows {
                    out.set(r0 + rr, cc, rm.get(rr, src_c));
                }
            }
            r0 += rm.rows;
        }
        Ok(Value::Matrix(out))
    }

    fn eval_cell_lit(&mut self, rows: &[Vec<Expr>]) -> Result<Value, String> {
        let mut grid: Vec<Vec<Value>> = Vec::new();
        for row in rows {
            if row.is_empty() {
                continue;
            }
            let mut vals = Vec::new();
            for e in row {
                vals.push(self.eval(e)?);
            }
            grid.push(vals);
        }
        if grid.is_empty() {
            return Ok(Value::Empty);
        }
        let cols = grid[0].len();
        for r in &grid {
            if r.len() != cols {
                return Err("cell literal: rows must have the same length".into());
            }
        }
        let nrows = grid.len();
        let mut items = Vec::with_capacity(nrows * cols);
        for c in 0..cols {
            for r in 0..nrows {
                items.push(grid[r][c].clone());
            }
        }
        Ok(Value::Cell(Cell { rows: nrows, cols, items }))
    }

    // ---- indexing ----

    fn eval_index(
        &mut self,
        base: &Expr,
        args: &[IndexArg],
        braces: bool,
    ) -> Result<Value, String> {
        // Call/index disambiguation for a bare name.
        if !braces {
            if let Expr::Var(name) = base {
                if !self.vars.contains_key(name) {
                    let argvals = self.eval_call_args(args)?;
                    let mut res = self.call_named(name, argvals, 1)?;
                    return Ok(res.drain(..).next().unwrap_or(Value::Empty));
                }
            }
        }
        let base_val = self.eval(base)?;
        self.index_value(base_val, args, braces)
    }

    fn index_value(
        &mut self,
        base: Value,
        args: &[IndexArg],
        braces: bool,
    ) -> Result<Value, String> {
        if braces {
            let cell = match base {
                Value::Cell(c) => c,
                _ => return Err("cell indexing {} requires a cell array".into()),
            };
            if args.len() == 1 {
                if matches!(args[0], IndexArg::All) {
                    // c(:) reshapes to a column cell (MATLAB).
                    let n = cell.numel();
                    return Ok(Value::Cell(Cell { rows: n, cols: 1, items: cell.items }));
                }
                let sel = self.resolve_sel(&args[0], cell.numel())?;
                if sel.scalar {
                    let idx = sel.idx[0];
                    return Ok(cell.items[idx].clone());
                }
                let (r, c) = if sel.row_vec {
                    (1, sel.idx.len())
                } else {
                    (sel.idx.len(), 1)
                };
                let mut items = Vec::with_capacity(sel.idx.len());
                for &i in &sel.idx {
                    items.push(cell.items[i].clone());
                }
                return Ok(Value::Cell(Cell { rows: r, cols: c, items }));
            }
            if args.len() == 2 {
                let rs = self.resolve_sel(&args[0], cell.rows)?;
                let cs = self.resolve_sel(&args[1], cell.cols)?;
                let mut items = Vec::with_capacity(rs.idx.len() * cs.idx.len());
                for &c in &cs.idx {
                    for &r in &rs.idx {
                        items.push(cell.items[c * cell.rows + r].clone());
                    }
                }
                return Ok(Value::Cell(Cell {
                    rows: rs.idx.len(),
                    cols: cs.idx.len(),
                    items,
                }));
            }
            return Err("cell indexing with >2 indices not supported yet".into());
        }
        match base {
            Value::Logical(m) => {
                // Indexing a logical array yields a logical array.
                let r = self.index_value(Value::Matrix(m), args, false)?;
                match r {
                    Value::Matrix(x) => Ok(Value::Logical(x)),
                    other => Ok(other),
                }
            }
            Value::Matrix(m) => {
                if args.len() == 1 {
                    if matches!(args[0], IndexArg::All) {
                        // A(:) reshapes to a column vector (MATLAB);
                        // column-major data order is unchanged.
                        let n = m.numel();
                        return Ok(Value::Matrix(Matrix::new(n, 1, m.data)));
                    }
                    let sel = self.resolve_sel(&args[0], m.numel())?;
                    if sel.scalar {
                        return Ok(Value::scalar(m.data[sel.idx[0]]));
                    }
                    let (r, c) = if sel.row_vec {
                        (1, sel.idx.len())
                    } else {
                        (sel.idx.len(), 1)
                    };
                    let data: Vec<f64> = sel.idx.iter().map(|&i| m.data[i]).collect();
                    return Ok(Value::Matrix(Matrix::new(r, c, data)));
                }
                if args.len() == 2 {
                    let rs = self.resolve_sel(&args[0], m.rows)?;
                    let cs = self.resolve_sel(&args[1], m.cols)?;
                    let mut out = Matrix::zeros(rs.idx.len(), cs.idx.len());
                    for (cj, &c) in cs.idx.iter().enumerate() {
                        for (ri, &r) in rs.idx.iter().enumerate() {
                            out.set(ri, cj, m.get(r, c));
                        }
                    }
                    return Ok(Value::Matrix(out));
                }
                Err(format!(
                    "indexing with {} indices not supported yet",
                    args.len()
                ))
            }
            Value::Str(s) => {
                let chars: Vec<char> = s.chars().collect();
                if args.len() != 1 {
                    return Err("string indexing takes one index (M1)".into());
                }
                if matches!(args[0], IndexArg::All) {
                    return Ok(Value::Str(s));
                }
                let sel = self.resolve_sel(&args[0], chars.len())?;
                let out: String = sel.idx.iter().map(|&i| chars[i]).collect();
                Ok(Value::Str(out))
            }
            Value::Cell(_) => Err("use {} to index a cell array".into()),
            Value::Struct(_) => Err("struct array indexing not supported yet".into()),
            Value::Empty => Err("indexing an empty value".into()),
        }
    }

    /// Resolve one index argument against a dimension size.
    /// Returns 0-based positions plus orientation flags.
    fn resolve_sel(&mut self, arg: &IndexArg, size: usize) -> Result<Sel, String> {
        match arg {
            IndexArg::All => Ok(Sel {
                idx: (0..size).collect(),
                row_vec: false,
                scalar: false,
            }),
            IndexArg::Expr(e) => {
                let sub = subst_end(e, size as f64);
                let v = self.eval(&sub)?;
                let m = match &v {
                    Value::Matrix(m) => m.clone(),
                    Value::Logical(m) => {
                        // Logical mask: must match the dimension
                        // exactly; selects the true positions.
                        if m.numel() != size {
                            return Err(
                                "logical index must match the indexed dimension".into()
                            );
                        }
                        let idx: Vec<usize> = m
                            .data
                            .iter()
                            .enumerate()
                            .filter(|(_, &x)| x != 0.0)
                            .map(|(i, _)| i)
                            .collect();
                        return Ok(Sel {
                            idx,
                            row_vec: m.rows == 1,
                            scalar: false,
                        });
                    }
                    Value::Empty => Matrix::empty(),
                    _ => return Err("index must be numeric".into()),
                };
                let mut idx = Vec::with_capacity(m.numel());
                for &x in &m.data {
                    if x < 1.0 || x > size as f64 || x != x.trunc() {
                        return Err("index exceeds matrix dimensions".into());
                    }
                    idx.push(x as usize - 1);
                }
                Ok(Sel {
                    scalar: m.numel() == 1,
                    row_vec: m.rows == 1,
                    idx,
                })
            }
        }
    }

    /// Like resolve_sel but allows indexes of size+1 (cell growth
    /// in assignment) and negative-free growth semantics.
    fn resolve_sel_grow(&mut self, arg: &IndexArg, size: usize) -> Result<Vec<usize>, String> {
        match arg {
            IndexArg::All => Ok((0..size).collect()),
            IndexArg::Expr(e) => {
                // `end` in growth position refers to size+1 slots
                // conceptually; use size so `c{end+1}` appends.
                let sub = subst_end(e, size as f64);
                let v = self.eval(&sub)?;
                let m = match &v {
                    Value::Matrix(m) => m.clone(),
                    Value::Empty => Matrix::empty(),
                    _ => return Err("index must be numeric".into()),
                };
                let mut idx = Vec::with_capacity(m.numel());
                for &x in &m.data {
                    if x < 1.0 || x != x.trunc() {
                        return Err("index must be a positive integer".into());
                    }
                    idx.push(x as usize - 1);
                }
                Ok(idx)
            }
        }
    }
}

struct Sel {
    idx: Vec<usize>,
    row_vec: bool,
    scalar: bool,
}

fn subst_end(e: &Expr, size: f64) -> Expr {
    match e {
        Expr::End => Expr::Num(size),
        Expr::Unary(op, a) => Expr::Unary(*op, Box::new(subst_end(a, size))),
        Expr::Binary(op, a, b) => {
            Expr::Binary(*op, Box::new(subst_end(a, size)), Box::new(subst_end(b, size)))
        }
        Expr::Range(a, s, b) => Expr::Range(
            Box::new(subst_end(a, size)),
            s.as_ref().map(|x| Box::new(subst_end(x, size))),
            Box::new(subst_end(b, size)),
        ),
        Expr::Index(base, args, braces) => Expr::Index(
            Box::new(subst_end(base, size)),
            args.iter()
                .map(|a| match a {
                    IndexArg::All => IndexArg::All,
                    IndexArg::Expr(x) => IndexArg::Expr(subst_end(x, size)),
                })
                .collect(),
            *braces,
        ),
        Expr::Field(base, name) => Expr::Field(Box::new(subst_end(base, size)), name.clone()),
        Expr::Transpose(a) => Expr::Transpose(Box::new(subst_end(a, size))),
        Expr::MatrixLit(rows) => Expr::MatrixLit(
            rows.iter()
                .map(|r| r.iter().map(|x| subst_end(x, size)).collect())
                .collect(),
        ),
        Expr::CellLit(rows) => Expr::CellLit(
            rows.iter()
                .map(|r| r.iter().map(|x| subst_end(x, size)).collect())
                .collect(),
        ),
        other => other.clone(),
    }
}

fn to_num_matrix(v: &Value) -> Result<Matrix, String> {
    match v {
        Value::Matrix(m) | Value::Logical(m) => Ok(m.clone()),
        Value::Empty => Ok(Matrix::empty()),
        _ => Err("numeric operands required".into()),
    }
}

fn broadcast(a: &Matrix, b: &Matrix, f: &dyn Fn(f64, f64) -> f64) -> Result<Matrix, String> {
    if a.numel() == 0 || b.numel() == 0 {
        return Ok(Matrix::empty());
    }
    let rows = a.rows.max(b.rows);
    let cols = a.cols.max(b.cols);
    if (a.rows != 1 && a.rows != rows)
        || (b.rows != 1 && b.rows != rows)
        || (a.cols != 1 && a.cols != cols)
        || (b.cols != 1 && b.cols != cols)
    {
        return Err("matrix dimensions must agree (broadcasting)".into());
    }
    let mut out = Matrix::zeros(rows, cols);
    for c in 0..cols {
        for r in 0..rows {
            let av = a.get(r.min(a.rows - 1), c.min(a.cols - 1));
            let bv = b.get(r.min(b.rows - 1), c.min(b.cols - 1));
            out.set(r, c, f(av, bv));
        }
    }
    Ok(out)
}

fn matmul(a: &Matrix, b: &Matrix) -> Matrix {
    let mut out = Matrix::zeros(a.rows, b.cols);
    for i in 0..a.rows {
        for k in 0..a.cols {
            let aik = a.get(i, k);
            if aik != 0.0 {
                for j in 0..b.cols {
                    out.set(i, j, out.get(i, j) + aik * b.get(k, j));
                }
            }
        }
    }
    out
}
