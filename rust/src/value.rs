//! Runtime values: dense double matrices (column-major, MATLAB
//! order), char arrays, cell arrays and scalar structs.
//!
//! Deliberately boring: no trait objects, no generic numeric
//! types. Clone-heavy evaluation is acceptable at this stage;
//! optimising storage (BLAS-backed) is Milestone 2.

/// Dense f64 matrix, column-major (MATLAB storage order).
#[derive(Clone, Debug, PartialEq)]
pub struct Matrix {
    pub rows: usize,
    pub cols: usize,
    /// Column-major data; `data.len() == rows * cols`.
    pub data: Vec<f64>,
}

impl Matrix {
    pub fn new(rows: usize, cols: usize, data: Vec<f64>) -> Matrix {
        debug_assert_eq!(data.len(), rows * cols);
        Matrix { rows, cols, data }
    }

    pub fn scalar(x: f64) -> Matrix {
        Matrix { rows: 1, cols: 1, data: vec![x] }
    }

    pub fn zeros(rows: usize, cols: usize) -> Matrix {
        Matrix { rows, cols, data: vec![0.0; rows * cols] }
    }

    pub fn ones(rows: usize, cols: usize) -> Matrix {
        Matrix { rows, cols, data: vec![1.0; rows * cols] }
    }

    pub fn eye(n: usize) -> Matrix {
        let mut m = Matrix::zeros(n, n);
        for i in 0..n {
            m.set(i, i, 1.0);
        }
        m
    }

    /// 0x0 empty matrix (the `zeros(0)` / `[]` shape).
    pub fn empty() -> Matrix {
        Matrix { rows: 0, cols: 0, data: Vec::new() }
    }

    pub fn numel(&self) -> usize {
        self.rows * self.cols
    }

    pub fn is_scalar(&self) -> bool {
        self.rows == 1 && self.cols == 1
    }

    /// First element (scalar value); 0.0 for empty.
    pub fn as_scalar(&self) -> f64 {
        if self.data.is_empty() { 0.0 } else { self.data[0] }
    }

    pub fn get(&self, r: usize, c: usize) -> f64 {
        self.data[c * self.rows + r]
    }

    pub fn set(&mut self, r: usize, c: usize, v: f64) {
        self.data[c * self.rows + r] = v;
    }

    pub fn transpose(&self) -> Matrix {
        let mut out = Matrix::zeros(self.cols, self.rows);
        for c in 0..self.cols {
            for r in 0..self.rows {
                out.set(c, r, self.get(r, c));
            }
        }
        out
    }

    /// Elements in column-major (linear-index) order.
    pub fn linear(&self) -> &[f64] {
        &self.data
    }

    /// Solve A*X = B by Gaussian elimination with partial
    /// pivoting. A must be square (n x n), B is n x k.
    pub fn solve(&self, b: &Matrix) -> Result<Matrix, String> {
        if self.rows != self.cols {
            return Err("mldivide: square matrix required at this stage".into());
        }
        let n = self.rows;
        if b.rows != n {
            return Err("mldivide: dimension mismatch".into());
        }
        let k = b.cols;
        // Augment [A | B] (row-major working copy for elimination).
        let width = n + k;
        let mut a: Vec<f64> = vec![0.0; n * width];
        for r in 0..n {
            for c in 0..n {
                a[r * width + c] = self.get(r, c);
            }
            for c in 0..k {
                a[r * width + n + c] = b.get(r, c);
            }
        }
        for col in 0..n {
            // Partial pivot: largest |value| in this column at/below col.
            let mut piv = col;
            let mut best = a[col * width + col].abs();
            for r in (col + 1)..n {
                let v = a[r * width + col].abs();
                if v > best {
                    best = v;
                    piv = r;
                }
            }
            if best == 0.0 {
                return Err("mldivide: matrix is singular".into());
            }
            if piv != col {
                for c in 0..width {
                    a.swap(col * width + c, piv * width + c);
                }
            }
            let d = a[col * width + col];
            for r in (col + 1)..n {
                let f = a[r * width + col] / d;
                if f != 0.0 {
                    for c in col..width {
                        let v = a[col * width + c] * f;
                        a[r * width + c] -= v;
                    }
                }
            }
        }
        // Back substitution.
        let mut x = Matrix::zeros(n, k);
        for c in 0..k {
            for i in (0..n).rev() {
                let mut s = a[i * width + n + c];
                for j in (i + 1)..n {
                    s -= a[i * width + j] * x.get(j, c);
                }
                x.set(i, c, s / a[i * width + i]);
            }
        }
        Ok(x)
    }

    /// Inverse of a square matrix via solve against identity.
    pub fn inverse(&self) -> Result<Matrix, String> {
        if self.rows != self.cols {
            return Err("inv: square matrix required".into());
        }
        self.solve(&Matrix::eye(self.rows))
    }
}

/// Cell array, column-major items.
#[derive(Clone, Debug)]
pub struct Cell {
    pub rows: usize,
    pub cols: usize,
    pub items: Vec<Value>,
}

impl Cell {
    pub fn numel(&self) -> usize {
        self.rows * self.cols
    }
    pub fn get_linear(&self, idx0: usize) -> Option<&Value> {
        self.items.get(idx0)
    }
}

#[derive(Clone, Debug)]
pub enum Value {
    Matrix(Matrix),
    /// Logical array (0/1 underlying); produced by comparisons,
    /// `true`/`false`, `&`/`|`/`~` on logicals. Kept distinct
    /// from double because logical indexing (`A(A>2)`) depends
    /// on provenance, exactly as in MATLAB and the reference.
    Logical(Matrix),
    Str(String),
    Cell(Cell),
    /// Single struct (scalar): ordered fields.
    Struct(Vec<(String, Value)>),
    /// The `[]` literal / no value.
    Empty,
}

impl Value {
    pub fn scalar(x: f64) -> Value {
        Value::Matrix(Matrix::scalar(x))
    }

    pub fn zero() -> Value {
        Value::scalar(0.0)
    }

    pub fn as_matrix(&self) -> Option<&Matrix> {
        match self {
            Value::Matrix(m) => Some(m),
            _ => None,
        }
    }

    /// Numeric scalar (Empty counts as 0 in the few places the
    /// evaluator allows it, matching MATLAB-ish leniency).
    pub fn as_f64(&self) -> Result<f64, String> {
        match self {
            Value::Matrix(m) | Value::Logical(m) if m.is_scalar() => Ok(m.as_scalar()),
            Value::Empty => Ok(0.0),
            _ => Err("scalar numeric value expected".into()),
        }
    }

    pub fn class_name(&self) -> &'static str {
        match self {
            Value::Matrix(_) => "double",
            Value::Logical(_) => "logical",
            Value::Str(_) => "char",
            Value::Cell(_) => "cell",
            Value::Struct(_) => "struct",
            Value::Empty => "double",
        }
    }
}

/// Format one number the way the reference `disp` does (probed
/// from the Python implementation): integral values print as
/// integers; others print with 6 significant digits (`%g`-style),
/// exponent form only outside [1e-4, 1e6) range of magnitudes.
pub fn fmt_num(x: f64) -> String {
    if x == 0.0 {
        return "0".into();
    }
    if x == x.trunc() && x.abs() < 1e21 {
        return format!("{:.0}", x);
    }
    let e = x.abs().log10().floor() as i32;
    if e < -4 || e >= 6 {
        // Scientific, 6 significant digits, trimmed, e±XX.
        let s = format!("{:.5e}", x); // e.g. "1.23000e-5"
        let (mant, exp) = s.split_once('e').unwrap();
        let mant = mant.trim_end_matches('0').trim_end_matches('.');
        let exp: i32 = exp.parse().unwrap_or(0);
        let sign = if exp < 0 { "-" } else { "+" };
        return format!("{}e{}{:02}", mant, sign, exp.abs());
    }
    // Fixed notation with (6 - 1 - digits_before_point) decimals.
    let decimals = if e >= 0 { (5 - e) as usize } else { (5 - e) as usize };
    let s = format!("{:.*}", decimals, x);
    let s = s.trim_end_matches('0').trim_end_matches('.').to_string();
    if s == "-0" { "0".into() } else { s }
}

/// MATLAB-style `disp` rendering (elements separated by two
/// spaces, rows by newlines) — matches the reference output
/// captured in the golden corpus.
pub fn disp_value(v: &Value) -> String {
    match v {
        // Logical arrays display as 0/1, like MATLAB.
        Value::Logical(m) => return disp_value(&Value::Matrix(m.clone())),
        Value::Matrix(m) => {
            if m.rows == 0 && m.cols == 0 {
                return "[]".into();
            }
            if m.numel() == 0 {
                return "[]".into();
            }
            let mut lines: Vec<String> = Vec::with_capacity(m.rows);
            for r in 0..m.rows {
                let row: Vec<String> = (0..m.cols)
                    .map(|c| fmt_num(m.get(r, c)))
                    .collect();
                lines.push(row.join("  "));
            }
            lines.join("\n")
        }
        Value::Str(s) => s.clone(),
        Value::Cell(c) => {
            // Full cell rendering comes later; M1 shows contents
            // so golden output stays predictable.
            let mut lines = Vec::new();
            for r in 0..c.rows {
                let row: Vec<String> = (0..c.cols)
                    .map(|cc| {
                        let idx = cc * c.rows + r;
                        match c.items.get(idx) {
                            Some(Value::Str(s)) => format!("'{}'", s),
                            Some(Value::Matrix(m)) if m.is_scalar() => {
                                fmt_num(m.as_scalar())
                            }
                            Some(_) => "{}".into(),
                            None => "[]".into(),
                        }
                    })
                    .collect();
                lines.push(format!("{{ {} }}", row.join("  ")));
            }
            lines.join("\n")
        }
        Value::Struct(fields) => {
            let mut s = String::from("struct with fields:");
            for (name, _) in fields {
                s.push_str(&format!("\n    {}", name));
            }
            s
        }
        Value::Empty => "[]".into(),
    }
}
