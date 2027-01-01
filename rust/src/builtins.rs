//! Built-in functions available in M1. Dispatch is a flat match
//! (no registry macros) so the surface is greppable. Functions
//! that need interpreter state (`clear`, `who`, `exist`,
//! `nargin`, ...) are intercepted by the evaluator instead.

use crate::value::{disp_value, fmt_num, Cell, Matrix, Value};

pub fn is_builtin(name: &str) -> bool {
    matches!(
        name,
        "disp" | "length" | "numel" | "size" | "zeros" | "ones" | "eye"
            | "sum" | "prod" | "max" | "min" | "mean" | "sqrt" | "exp" | "log"
            | "log10" | "sin" | "cos" | "tan" | "asin" | "acos" | "atan" | "sinh"
            | "cosh" | "abs" | "floor" | "ceil" | "round" | "fix" | "sign" | "rem"
            | "mod" | "transpose" | "inv" | "linspace" | "diag" | "triu" | "tril"
            | "sort" | "find" | "struct" | "cell" | "isnumeric" | "isscalar"
            | "isempty" | "ischar" | "iscell" | "isstruct" | "isnan" | "isinf"
            | "num2str" | "str2double" | "fprintf" | "error" | "rand" | "randn"
            | "strcmp" | "strcat" | "upper" | "lower" | "cumsum" | "diff"
            | "repmat" | "double" | "full" | "clc" | "eoq" | "any" | "true"
            | "false"
    )
}

fn to_matrix(v: &Value) -> Result<Matrix, String> {
    match v {
        Value::Matrix(m) | Value::Logical(m) => Ok(m.clone()),
        Value::Empty => Ok(Matrix::empty()),
        _ => Err("numeric matrix expected".into()),
    }
}

fn scalar(v: &Value, ctx: &str) -> Result<f64, String> {
    v.as_f64().map_err(|e| format!("{}: {}", ctx, e))
}

fn dims2(args: &[Value], fname: &str) -> Result<(usize, usize), String> {
    let to_usize = |v: &Value| -> Result<usize, String> {
        let x = scalar(v, fname)?;
        if x < 0.0 || x != x.trunc() {
            return Err(format!("{}: size must be a non-negative integer", fname));
        }
        Ok(x as usize)
    };
    match args.len() {
        0 => Ok((0, 0)),
        1 => {
            let n = to_usize(&args[0])?;
            Ok((n, n))
        }
        _ => Ok((to_usize(&args[0])?, to_usize(&args[1])?)),
    }
}

fn map1(m: &Matrix, f: impl Fn(f64) -> f64) -> Value {
    Value::Matrix(Matrix::new(
        m.rows,
        m.cols,
        m.data.iter().map(|&x| f(x)).collect(),
    ))
}

fn elemwise2(
    a: &Matrix,
    b: &Matrix,
    f: &dyn Fn(f64, f64) -> f64,
) -> Result<Matrix, String> {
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
        return Err("matrix dimensions must agree".into());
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

fn next_rand(rng: &mut u64) -> f64 {
    // xorshift64*
    let mut x = *rng;
    if x == 0 {
        x = 0x9E3779B97F4A7C15;
    }
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    *rng = x;
    let out = x.wrapping_mul(0x2545F4914F6CDD1D);
    ((out >> 11) as f64) / (1u64 << 53) as f64
}

fn randn_one(rng: &mut u64) -> f64 {
    // Box-Muller (discards the second variate; determinism first)
    let u1 = next_rand(rng).max(1e-300);
    let u2 = next_rand(rng);
    (-2.0 * u1.ln()).sqrt() * (2.0 * std::f64::consts::PI * u2).cos()
}

#[derive(Clone, Copy, PartialEq)]
enum Reduce {
    Sum,
    Prod,
    Max,
    Min,
    Mean,
}

/// Reduce along a dimension. Returns (values, optional indices).
fn reduce(
    m: &Matrix,
    mode: Reduce,
    dim_arg: Option<usize>,
    want_index: bool,
) -> (Matrix, Option<Matrix>) {
    if m.numel() == 0 {
        return (Matrix::scalar(0.0), want_index.then(|| Matrix::scalar(0.0)));
    }
    // Effective dimension: explicit, else first non-singleton.
    let dim = dim_arg.unwrap_or(if m.rows == 1 && m.cols != 1 { 2 } else { 1 });
    let (out_rows, out_cols, lines, span) = if dim == 1 {
        (1usize, m.cols, m.cols, m.rows)
    } else {
        (m.rows, 1usize, m.rows, m.cols)
    };
    let mut vals = Matrix::zeros(out_rows, out_cols);
    let mut idxs = Matrix::zeros(out_rows, out_cols);
    for line in 0..lines {
        let get = |k: usize| -> f64 {
            if dim == 1 {
                m.get(k, line)
            } else {
                m.get(line, k)
            }
        };
        let mut acc: f64;
        let mut best_idx = 0usize;
        match mode {
            Reduce::Sum => {
                acc = 0.0;
                for k in 0..span {
                    acc += get(k);
                }
            }
            Reduce::Prod => {
                acc = 1.0;
                for k in 0..span {
                    acc *= get(k);
                }
            }
            Reduce::Max | Reduce::Min => {
                acc = get(0);
                for k in 1..span {
                    let v = get(k);
                    let better = if mode == Reduce::Max { v > acc } else { v < acc };
                    if better {
                        acc = v;
                        best_idx = k;
                    }
                }
            }
            Reduce::Mean => {
                acc = 0.0;
                for k in 0..span {
                    acc += get(k);
                }
                acc /= span as f64;
            }
        }
        if dim == 1 {
            vals.set(0, line, acc);
            idxs.set(0, line, (best_idx + 1) as f64);
        } else {
            vals.set(line, 0, acc);
            idxs.set(line, 0, (best_idx + 1) as f64);
        }
    }
    (vals, want_index.then_some(idxs))
}

fn shape_of(v: &Value) -> (usize, usize) {
    match v {
        Value::Matrix(m) | Value::Logical(m) => (m.rows, m.cols),
        Value::Cell(c) => (c.rows, c.cols),
        Value::Str(s) => (1, s.chars().count()),
        Value::Struct(_) => (1, 1),
        Value::Empty => (0, 0),
    }
}

fn numel_of(v: &Value) -> usize {
    match v {
        Value::Matrix(m) | Value::Logical(m) => m.numel(),
        Value::Cell(c) => c.numel(),
        Value::Str(s) => s.chars().count(),
        Value::Struct(_) => 1,
        Value::Empty => 0,
    }
}

fn is_all_flag(v: &Value) -> bool {
    matches!(v, Value::Str(s) if s == "all")
}

fn parse_fprintf(fmt: &str, args: &[Value]) -> String {
    let mut out = String::new();
    let chars: Vec<char> = fmt.chars().collect();
    let mut i = 0usize;
    let mut argi = 0usize;
    while i < chars.len() {
        let c = chars[i];
        if c == '\\' && i + 1 < chars.len() {
            let n = chars[i + 1];
            match n {
                'n' => out.push('\n'),
                't' => out.push('\t'),
                'r' => out.push('\r'),
                '\\' => out.push('\\'),
                _ => {
                    out.push('\\');
                    out.push(n);
                }
            }
            i += 2;
            continue;
        }
        if c == '%' && i + 1 < chars.len() {
            if chars[i + 1] == '%' {
                out.push('%');
                i += 2;
                continue;
            }
            // Parse optional precision .N then a conversion letter.
            let mut j = i + 1;
            let mut prec: Option<usize> = None;
            if j < chars.len() && chars[j] == '.' {
                j += 1;
                let start = j;
                while j < chars.len() && chars[j].is_ascii_digit() {
                    j += 1;
                }
                let text: String = chars[start..j].iter().collect();
                prec = text.parse().ok();
            }
            if j < chars.len() {
                let conv = chars[j];
                let arg = args.get(argi);
                argi += 1;
                match (conv, arg) {
                    ('d' | 'i', Some(v)) => {
                        let x = v.as_f64().unwrap_or(0.0);
                        out.push_str(&format!("{}", x.round() as i64));
                    }
                    ('f', Some(v)) => {
                        let x = v.as_f64().unwrap_or(0.0);
                        let p = prec.unwrap_or(6);
                        out.push_str(&format!("{:.*}", p, x));
                    }
                    ('g' | 'e', Some(v)) => {
                        let x = v.as_f64().unwrap_or(0.0);
                        out.push_str(&fmt_num(x));
                    }
                    ('s', Some(v)) => match v {
                        Value::Str(s) => out.push_str(s),
                        _ => out.push_str(&disp_value(v)),
                    },
                    _ => {
                        out.push('%');
                        out.push(conv);
                    }
                }
                i = j + 1;
                continue;
            }
        }
        out.push(c);
        i += 1;
    }
    out
}

fn out1(v: Value, nout: usize) -> Vec<Value> {
    let mut v = vec![v];
    while v.len() < nout.max(1) {
        v.push(Value::Empty);
    }
    v
}

pub fn call(
    name: &str,
    args: Vec<Value>,
    nout: usize,
    rng: &mut u64,
    out: &mut Vec<String>,
) -> Result<Vec<Value>, String> {
    match name {
        "disp" => {
            if args.is_empty() {
                return Err("disp: missing argument".into());
            }
            out.push(disp_value(&args[0]));
            Ok(out1(Value::Empty, nout))
        }
        "clc" => Ok(out1(Value::Empty, nout)),
        "error" => {
            let msg = match args.first() {
                Some(Value::Str(s)) => s.clone(),
                Some(v) => disp_value(v),
                None => "error".into(),
            };
            Err(msg)
        }
        "fprintf" => {
            if args.is_empty() {
                return Err("fprintf: missing format".into());
            }
            let fmt = match &args[0] {
                Value::Str(s) => s.clone(),
                v => disp_value(v),
            };
            let text = parse_fprintf(&fmt, &args[1..]);
            let text = text.strip_suffix('\n').unwrap_or(&text).to_string();
            out.push(text);
            Ok(out1(Value::Empty, nout))
        }
        "length" => {
            let v = args.first().ok_or("length: missing argument")?;
            let n = match v {
                Value::Matrix(m) | Value::Logical(m) => m.rows.max(m.cols),
                Value::Cell(c) => c.rows.max(c.cols),
                Value::Str(s) => s.chars().count(),
                Value::Struct(_) => 1,
                Value::Empty => 0,
            };
            Ok(out1(Value::scalar(n as f64), nout))
        }
        "numel" => {
            let v = args.first().ok_or("numel: missing argument")?;
            Ok(out1(Value::scalar(numel_of(v) as f64), nout))
        }
        "size" => {
            let v = args.first().ok_or("size: missing argument")?;
            let (r, c) = shape_of(v);
            if args.len() >= 2 {
                let d = scalar(&args[1], "size")? as usize;
                let x = match d {
                    1 => r,
                    2 => c,
                    _ => 1,
                };
                return Ok(out1(Value::scalar(x as f64), nout));
            }
            let mut res = vec![Value::Matrix(Matrix::new(
                1,
                2,
                vec![r as f64, c as f64],
            ))];
            if nout >= 2 {
                res.push(Value::scalar(c as f64));
                res[0] = Value::scalar(r as f64);
            }
            while res.len() < nout.max(1) {
                res.push(Value::Empty);
            }
            Ok(res)
        }
        "zeros" => {
            let (r, c) = dims2(&args, "zeros")?;
            Ok(out1(Value::Matrix(Matrix::zeros(r, c)), nout))
        }
        "ones" => {
            let (r, c) = dims2(&args, "ones")?;
            Ok(out1(Value::Matrix(Matrix::ones(r, c)), nout))
        }
        "eye" => {
            let (r, c) = if args.len() >= 2 {
                dims2(&args, "eye")?
            } else if args.len() == 1 {
                let n = scalar(&args[0], "eye")? as usize;
                (n, n)
            } else {
                (0, 0)
            };
            let mut m = Matrix::zeros(r, c);
            for i in 0..r.min(c) {
                m.set(i, i, 1.0);
            }
            Ok(out1(Value::Matrix(m), nout))
        }
        "sum" | "prod" | "mean" | "max" | "min" => {
            let v = args.first().ok_or("missing argument")?;
            let mode = match name {
                "sum" => Reduce::Sum,
                "prod" => Reduce::Prod,
                "mean" => Reduce::Mean,
                "max" => Reduce::Max,
                _ => Reduce::Min,
            };
            if args.get(1).map(is_all_flag).unwrap_or(false) && numel_of(v) > 0 {
                let m = to_matrix(v)?;
                // Grand reduction over all elements:
                let init = match mode {
                    Reduce::Sum | Reduce::Mean => 0.0,
                    Reduce::Prod => 1.0,
                    Reduce::Max => f64::NEG_INFINITY,
                    Reduce::Min => f64::INFINITY,
                };
                let mut acc = init;
                for &x in &m.data {
                    match mode {
                        Reduce::Sum | Reduce::Mean => acc += x,
                        Reduce::Prod => acc *= x,
                        Reduce::Max => acc = acc.max(x),
                        Reduce::Min => acc = acc.min(x),
                    }
                }
                if mode == Reduce::Mean {
                    acc /= m.numel() as f64;
                }
                return Ok(out1(Value::scalar(acc), nout));
            }
            // Two-argument max/min is the elementwise form
            // (MATLAB): min(A, B). The dimension form needs the
            // [] placeholder: min(A, [], dim).
            if (mode == Reduce::Max || mode == Reduce::Min)
                && args.len() >= 2
                && !matches!(args[1], Value::Empty)
                && !is_all_flag(&args[1])
            {
                let a = to_matrix(v)?;
                let b = to_matrix(&args[1])?;
                let f = |x: f64, y: f64| -> f64 {
                    if mode == Reduce::Max {
                        x.max(y)
                    } else {
                        x.min(y)
                    }
                };
                let res = elemwise2(&a, &b, &f)?;
                return Ok(out1(Value::Matrix(res), nout));
            }
            let dim = if args.len() >= 3 {
                match &args[2] {
                    Value::Matrix(m) if m.is_scalar() => Some(m.as_scalar() as usize),
                    _ => None,
                }
            } else {
                match args.get(1) {
                    Some(Value::Matrix(m)) if m.is_scalar() => {
                        Some(m.as_scalar() as usize)
                    }
                    _ => None,
                }
            };
            let m = to_matrix(v)?;
            let want_idx = (mode == Reduce::Max || mode == Reduce::Min) && nout >= 2;
            let (vals, idxs) = reduce(&m, mode, dim, want_idx);
            let mut res = vec![Value::Matrix(vals)];
            if let Some(idxs) = idxs {
                res.push(Value::Matrix(idxs));
            }
            while res.len() < nout.max(1) {
                res.push(Value::Empty);
            }
            Ok(res)
        }
        "sqrt" => unary(&args, "sqrt", f64::sqrt, nout),
        "exp" => unary(&args, "exp", f64::exp, nout),
        "log" => unary(&args, "log", f64::ln, nout),
        "log10" => unary(&args, "log10", f64::log10, nout),
        "sin" => unary(&args, "sin", f64::sin, nout),
        "cos" => unary(&args, "cos", f64::cos, nout),
        "tan" => unary(&args, "tan", f64::tan, nout),
        "asin" => unary(&args, "asin", f64::asin, nout),
        "acos" => unary(&args, "acos", f64::acos, nout),
        "atan" => unary(&args, "atan", f64::atan, nout),
        "sinh" => unary(&args, "sinh", f64::sinh, nout),
        "cosh" => unary(&args, "cosh", f64::cosh, nout),
        "abs" => unary(&args, "abs", f64::abs, nout),
        "floor" => unary(&args, "floor", f64::floor, nout),
        "ceil" => unary(&args, "ceil", f64::ceil, nout),
        "round" => unary(&args, "round", f64::round, nout),
        "fix" => unary(&args, "fix", f64::trunc, nout),
        "sign" => unary(&args, "sign", |x| x.signum(), nout),
        "rem" | "mod" => {
            if args.len() < 2 {
                return Err(format!("{}: two arguments required", name));
            }
            let a = to_matrix(&args[0])?;
            let b = scalar(&args[1], name)?;
            let f = |x: f64| -> f64 {
                if name == "rem" {
                    x - b * (x / b).trunc()
                } else {
                    x - b * (x / b).floor()
                }
            };
            Ok(out1(map1(&a, f), nout))
        }
        "transpose" => {
            let m = to_matrix(args.first().ok_or("transpose: missing argument")?)?;
            Ok(out1(Value::Matrix(m.transpose()), nout))
        }
        "inv" => {
            let m = to_matrix(args.first().ok_or("inv: missing argument")?)?;
            Ok(out1(Value::Matrix(m.inverse()?), nout))
        }
        "any" => {
            let m = to_matrix(args.first().ok_or("any: missing argument")?)?;
            if m.numel() == 0 {
                return Ok(out1(Value::Matrix(Matrix::empty()), nout));
            }
            let dim = match args.get(1) {
                Some(v) => scalar(v, "any")? as usize,
                None => {
                    if m.rows == 1 && m.cols != 1 {
                        2
                    } else {
                        1
                    }
                }
            };
            if dim == 2 {
                let mut out_m = Matrix::zeros(m.rows, 1);
                for r in 0..m.rows {
                    let mut a = 0.0;
                    for c in 0..m.cols {
                        if m.get(r, c) != 0.0 {
                            a = 1.0;
                        }
                    }
                    out_m.set(r, 0, a);
                }
                Ok(out1(Value::Matrix(out_m), nout))
            } else {
                let mut out_m = Matrix::zeros(1, m.cols);
                for c in 0..m.cols {
                    let mut a = 0.0;
                    for r in 0..m.rows {
                        if m.get(r, c) != 0.0 {
                            a = 1.0;
                        }
                    }
                    out_m.set(0, c, a);
                }
                Ok(out1(Value::Matrix(out_m), nout))
            }
        }
        "true" | "false" => {
            let (r, c) = dims2(&args, name)?;
            let fill = if name == "true" { 1.0 } else { 0.0 };
            Ok(out1(
                Value::Logical(Matrix::new(r, c, vec![fill; r * c])),
                nout,
            ))
        }
        "eoq" => {
            // Economic order quantity Q* = sqrt(2DS/H), matching
            // the reference implementation's semantics and domain
            // validation (D, S >= 0, H > 0, all finite scalars).
            if args.len() != 3 {
                return Err(format!(
                    "eoq سه ورودی می‌خواهد، {} داده شد: Q = eoq(D, S, H) — تقاضای سالانه، هزینهٔ هر سفارش، هزینهٔ نگهداری هر واحد در سال",
                    args.len()
                ));
            }
            let mut v = [0.0f64; 3];
            for (i, a) in args.iter().enumerate() {
                let x = scalar(a, "eoq")?;
                if !x.is_finite() {
                    return Err("eoq: ورودی‌ها باید عدد متناهی باشند".into());
                }
                v[i] = x;
            }
            let (d, s, h) = (v[0], v[1], v[2]);
            if d < 0.0 || s < 0.0 || h <= 0.0 {
                return Err(
                    "eoq: تقاضا و هزینهٔ سفارش نامنفی و هزینهٔ نگهداری مثبت است: Q = eoq(D, S, H)"
                        .into(),
                );
            }
            Ok(out1(Value::scalar((2.0 * d * s / h).sqrt()), nout))
        }
        "linspace" => {
            if args.len() < 2 {
                return Err("linspace: two arguments required".into());
            }
            let a = scalar(&args[0], "linspace")?;
            let b = scalar(&args[1], "linspace")?;
            let n = if args.len() >= 3 {
                scalar(&args[2], "linspace")? as usize
            } else {
                100
            };
            let mut data = Vec::with_capacity(n);
            if n == 1 {
                data.push(b);
            } else if n > 1 {
                for i in 0..n {
                    data.push(a + (b - a) * i as f64 / (n - 1) as f64);
                }
            }
            Ok(out1(Value::Matrix(Matrix::new(1, n, data)), nout))
        }
        "diag" => {
            let m = to_matrix(args.first().ok_or("diag: missing argument")?)?;
            if m.rows == m.cols && m.rows > 0 {
                let mut d = Vec::with_capacity(m.rows);
                for i in 0..m.rows {
                    d.push(m.get(i, i));
                }
                Ok(out1(Value::Matrix(Matrix::new(m.rows, 1, d)), nout))
            } else {
                let n = m.rows.max(m.cols);
                let mut d = Matrix::zeros(n, n);
                for i in 0..n.min(m.numel().min(m.rows).min(m.cols)) {
                    d.set(i, i, m.get(i, i));
                }
                let k = m.data.len().min(m.rows);
                for i in 0..k.min(m.cols) {
                    d.set(i, i, m.get(i, i));
                }
                Ok(out1(Value::Matrix(d), nout))
            }
        }
        "triu" | "tril" => {
            let m = to_matrix(args.first().ok_or("missing argument")?)?;
            let k: i64 = if args.len() >= 2 {
                scalar(&args[1], name)? as i64
            } else {
                0
            };
            let mut out_m = m.clone();
            for r in 0..m.rows {
                for c in 0..m.cols {
                    let d = c as i64 - r as i64;
                    let zero = if name == "triu" { d < k } else { d > k };
                    if zero {
                        out_m.set(r, c, 0.0);
                    }
                }
            }
            Ok(out1(Value::Matrix(out_m), nout))
        }
        "sort" => {
            let m = to_matrix(args.first().ok_or("sort: missing argument")?)?;
            let descend = args
                .iter()
                .any(|a| matches!(a, Value::Str(s) if s == "descend"));
            let dim2 = args
                .iter()
                .any(|a| matches!(a, Value::Matrix(x) if x.is_scalar() && x.as_scalar() == 2.0));
            let mut out_m = m.clone();
            if dim2 && m.rows > 0 {
                for r in 0..m.rows {
                    let mut row: Vec<f64> = (0..m.cols).map(|c| m.get(r, c)).collect();
                    row.sort_by(|a, b| {
                        if descend {
                            b.partial_cmp(a).unwrap_or(std::cmp::Ordering::Equal)
                        } else {
                            a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal)
                        }
                    });
                    for (c, v) in row.into_iter().enumerate() {
                        out_m.set(r, c, v);
                    }
                }
            } else {
                for c in 0..m.cols {
                    let mut col: Vec<f64> = (0..m.rows).map(|r| m.get(r, c)).collect();
                    col.sort_by(|a, b| {
                        if descend {
                            b.partial_cmp(a).unwrap_or(std::cmp::Ordering::Equal)
                        } else {
                            a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal)
                        }
                    });
                    for (r, v) in col.into_iter().enumerate() {
                        out_m.set(r, c, v);
                    }
                }
            }
            Ok(out1(Value::Matrix(out_m), nout))
        }
        "find" => {
            let m = to_matrix(args.first().ok_or("find: missing argument")?)?;
            let mut idx: Vec<f64> = Vec::new();
            for (i, &x) in m.data.iter().enumerate() {
                if x != 0.0 {
                    idx.push((i + 1) as f64);
                }
            }
            let (r, c) = if m.rows == 1 && m.cols > 1 {
                (1, idx.len())
            } else {
                (idx.len(), 1)
            };
            Ok(out1(Value::Matrix(Matrix::new(r, c, idx)), nout))
        }
        "struct" => {
            if args.len() % 2 != 0 {
                return Err("struct: arguments must come in name/value pairs".into());
            }
            let mut fields: Vec<(String, Value)> = Vec::new();
            let mut i = 0;
            while i < args.len() {
                let fname = match &args[i] {
                    Value::Str(s) => s.clone(),
                    _ => return Err("struct: field names must be strings".into()),
                };
                fields.push((fname, args[i + 1].clone()));
                i += 2;
            }
            Ok(out1(Value::Struct(fields), nout))
        }
        "cell" => {
            let (r, c) = dims2(&args, "cell")?;
            Ok(out1(
                Value::Cell(Cell { rows: r, cols: c, items: vec![Value::Empty; r * c] }),
                nout,
            ))
        }
        "rand" | "randn" => {
            let (r, c) = dims2(&args, name)?;
            let mut data = Vec::with_capacity(r * c);
            for _ in 0..r * c {
                data.push(if name == "rand" {
                    next_rand(rng)
                } else {
                    randn_one(rng)
                });
            }
            Ok(out1(Value::Matrix(Matrix::new(r, c, data)), nout))
        }
        "cumsum" => {
            let m = to_matrix(args.first().ok_or("cumsum: missing argument")?)?;
            let mut out_m = m.clone();
            if m.cols == 1 || m.rows == 1 && m.cols > 1 {
                // vector: cumulative along its length
                let mut acc = 0.0;
                if m.rows == 1 {
                    for c in 0..m.cols {
                        acc += m.get(0, c);
                        out_m.set(0, c, acc);
                    }
                } else {
                    for r in 0..m.rows {
                        acc += m.get(r, 0);
                        out_m.set(r, 0, acc);
                    }
                }
            } else {
                for c in 0..m.cols {
                    let mut acc = 0.0;
                    for r in 0..m.rows {
                        acc += m.get(r, c);
                        out_m.set(r, c, acc);
                    }
                }
            }
            Ok(out1(Value::Matrix(out_m), nout))
        }
        "diff" => {
            let m = to_matrix(args.first().ok_or("diff: missing argument")?)?;
            if m.rows == 1 && m.cols >= 1 {
                let mut d = Vec::with_capacity(m.cols.saturating_sub(1));
                for c in 1..m.cols {
                    d.push(m.get(0, c) - m.get(0, c - 1));
                }
                let n = d.len();
                Ok(out1(Value::Matrix(Matrix::new(1, n, d)), nout))
            } else if m.cols == 1 {
                let mut d = Vec::with_capacity(m.rows.saturating_sub(1));
                for r in 1..m.rows {
                    d.push(m.get(r, 0) - m.get(r - 1, 0));
                }
                let n = d.len();
                Ok(out1(Value::Matrix(Matrix::new(n, 1, d)), nout))
            } else {
                let mut out_m = Matrix::zeros(m.rows.saturating_sub(1), m.cols);
                for r in 1..m.rows {
                    for c in 0..m.cols {
                        out_m.set(r - 1, c, m.get(r, c) - m.get(r - 1, c));
                    }
                }
                Ok(out1(Value::Matrix(out_m), nout))
            }
        }
        "repmat" => {
            if args.len() < 3 {
                return Err("repmat: three arguments required".into());
            }
            let a = to_matrix(&args[0])?;
            let r = scalar(&args[1], "repmat")? as usize;
            let c = scalar(&args[2], "repmat")? as usize;
            let mut out_m = Matrix::zeros(a.rows * r, a.cols * c);
            for i in 0..r {
                for j in 0..c {
                    for rr in 0..a.rows {
                        for cc in 0..a.cols {
                            out_m.set(i * a.rows + rr, j * a.cols + cc, a.get(rr, cc));
                        }
                    }
                }
            }
            Ok(out1(Value::Matrix(out_m), nout))
        }
        "isnumeric" => pred(&args, |v| matches!(v, Value::Matrix(_) | Value::Empty), nout),
        "isscalar" => pred(
            &args,
            |v| match v {
                Value::Matrix(m) => m.numel() == 1,
                Value::Str(s) => s.chars().count() == 1,
                _ => false,
            },
            nout,
        ),
        "isempty" => pred(&args, |v| numel_of(v) == 0, nout),
        "ischar" => pred(&args, |v| matches!(v, Value::Str(_)), nout),
        "iscell" => pred(&args, |v| matches!(v, Value::Cell(_)), nout),
        "isstruct" => pred(&args, |v| matches!(v, Value::Struct(_)), nout),
        "isnan" => {
            let m = to_matrix(args.first().ok_or("isnan: missing argument")?)?;
            Ok(out1(map1(&m, |x| if x.is_nan() { 1.0 } else { 0.0 }), nout))
        }
        "isinf" => {
            let m = to_matrix(args.first().ok_or("isinf: missing argument")?)?;
            Ok(out1(map1(&m, |x| if x.is_infinite() { 1.0 } else { 0.0 }), nout))
        }
        "num2str" => {
            let v = args.first().ok_or("num2str: missing argument")?;
            let x = scalar(v, "num2str")?;
            Ok(out1(Value::Str(fmt_num(x)), nout))
        }
        "str2double" => {
            let v = args.first().ok_or("str2double: missing argument")?;
            match v {
                Value::Str(s) => {
                    let x: f64 = s.trim().parse().unwrap_or(f64::NAN);
                    Ok(out1(Value::scalar(x), nout))
                }
                _ => Err("str2double: string expected".into()),
            }
        }
        "strcmp" => {
            if args.len() < 2 {
                return Err("strcmp: two arguments required".into());
            }
            let a = match &args[0] {
                Value::Str(s) => s.clone(),
                v => disp_value(v),
            };
            let b = match &args[1] {
                Value::Str(s) => s.clone(),
                v => disp_value(v),
            };
            Ok(out1(Value::scalar(if a == b { 1.0 } else { 0.0 }), nout))
        }
        "strcat" => {
            let mut s = String::new();
            for a in &args {
                match a {
                    Value::Str(x) => s.push_str(x),
                    v => s.push_str(&disp_value(v)),
                }
            }
            Ok(out1(Value::Str(s), nout))
        }
        "upper" => {
            match args.first() {
                Some(Value::Str(s)) => Ok(out1(Value::Str(s.to_uppercase()), nout)),
                _ => Err("upper: string expected".into()),
            }
        }
        "lower" => {
            match args.first() {
                Some(Value::Str(s2)) => Ok(out1(Value::Str(s2.to_lowercase()), nout)),
                _ => Err("lower: string expected".into()),
            }
        }
        "double" | "full" => {
            let v = args.first().cloned().unwrap_or(Value::Empty);
            Ok(out1(v, nout))
        }
        _ => Err(format!("builtin '{}' not implemented", name)),
    }
}

fn unary(
    args: &[Value],
    fname: &str,
    f: impl Fn(f64) -> f64,
    nout: usize,
) -> Result<Vec<Value>, String> {
    let v = args.first().ok_or_else(|| format!("{}: missing argument", fname))?;
    let m = to_matrix(v)?;
    Ok(out1(map1(&m, f), nout))
}

fn pred(args: &[Value], f: impl Fn(&Value) -> bool, nout: usize) -> Result<Vec<Value>, String> {
    let v = args.first().ok_or("missing argument")?;
    Ok(out1(Value::scalar(if f(v) { 1.0 } else { 0.0 }), nout))
}
