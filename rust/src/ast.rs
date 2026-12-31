//! AST for the M1 subset of the language.

#[derive(Clone, Debug)]
pub enum Expr {
    Num(f64),
    Str(String),
    Var(String),
    /// `end` inside an index expression; resolved by the
    /// indexing evaluator against the relevant dimension size.
    End,
    Unary(UnOp, Box<Expr>),
    Binary(BinOp, Box<Expr>, Box<Expr>),
    /// lo:hi or lo:step:hi
    Range(Box<Expr>, Option<Box<Expr>>, Box<Expr>),
    MatrixLit(Vec<Vec<Expr>>),
    CellLit(Vec<Vec<Expr>>),
    /// base(args) or base{args}; plain `(...)` is a call when the
    /// base is a bare name resolving to a function.
    Index(Box<Expr>, Vec<IndexArg>, bool),
    Field(Box<Expr>, String),
    Transpose(Box<Expr>),
}

#[derive(Clone, Debug, PartialEq)]
pub enum IndexArg {
    Expr(Expr),
    /// `:`
    All,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum UnOp {
    Neg,
    Pos,
    Not,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum BinOp {
    Add,
    Sub,
    Mul,
    Div,
    MlDiv,
    Pow,
    EMul,
    EDiv,
    EMlDiv,
    EPow,
    Eq,
    Ne,
    Lt,
    Le,
    Gt,
    Ge,
    And,  // &
    Or,   // |
    And2, // &&
    Or2,  // ||
}

#[derive(Clone, Debug)]
pub enum AssignTarget {
    Var(String),
    Index { name: String, args: Vec<IndexArg>, braces: bool },
    Field(Box<AssignTarget>, String),
}

#[derive(Clone, Debug)]
pub struct FuncDef {
    pub name: String,
    pub outs: Vec<String>,
    pub ins: Vec<String>,
    pub body: Vec<Stmt>,
}

#[derive(Clone, Debug)]
pub enum Stmt {
    /// Expression statement; bool = suppress echo (`;`).
    Expr(Expr, bool),
    Assign(AssignTarget, Expr, bool),
    /// `[u, v] = f(...)`
    MultiAssign(Vec<String>, Expr, bool),
    If(Vec<(Option<Expr>, Vec<Stmt>)>),
    For(String, Expr, Vec<Stmt>),
    While(Expr, Vec<Stmt>),
    Function(FuncDef),
    Return,
    Break,
    Continue,
}
