# matlab-revival — prototype

A MATLAB successor prototype: MATLAB-like syntax (matrix-first, 1-based
indexing), free, with an Industrial Engineering toolbox built in.
Project name is a placeholder; naming is Vafa's call.
Full spec (Persian): `SPEC-fa.md`. Known differences from MATLAB, each pinned by a test probe: `COMPAT-fa.md`. Persian docs with runnable Industrial Engineering course examples: `DOCS-fa.md` (every example block is executed by the test suite). Migrating MATLAB code: `MIGRATION-fa.md`. Solved operations-research examples chapter by chapter: `OR-EXAMPLES-fa.md` (both files' example blocks are executed by the test suite).

## Run

```bash
cd ~/workspace/matlab-revival
./taraz                  # interactive REPL (or: python3 mr.py --repl)
./taraz demo.m           # run the demo script
./taraz -e "disp(eoq(10000,50,2))"   # one-line code (-batch too)
./taraz --version        # taraz 1.32.0
./install.sh             # install the taraz command (pip --user, offline)
python3 test_mr.py       # run the test suite (1744 assertions, incl. seeded fuzz)
python3 bench.py         # loop benchmark (median of 5, results verified)
python3 fuzz_parser.py   # seeded parser fuzz (language errors only)
python3 differential.py  # differential tests vs recorded references
python3 coverage_report.py  # line coverage of mr.py -> COVERAGE-fa.md
python3 mr.py demo2.m    # phase-1 demo: user functions + elseif
```

Requires Python 3.12 with numpy and scipy (both already installed on this
machine; nothing was pip-installed). `linprog` uses scipy's HiGHS solver.

## What works

- Matrix literals `[1 2; 3 4]`, variables, comments (`%`), strings
- Arithmetic: `+ - * / ^`, element-wise `.* ./ .^`, transpose `A'`
- Comparisons `== ~= < > <= >=` returning a real logical type, element-wise
  logic `& | ~` with scalar broadcast and MATLAB precedence
  (relational > `&` > `|` > `&&` > `||`), short-circuit `&& ||`, and
  boolean-mask indexing: `A(A>2)` (column vector), `A(mask,:)` /
  `A(:,mask)`, mask assignment `A(A>2)=0` / `A(mask)=[...]`, string masks.
  Arithmetic on logicals converts to double (`sum(A>2)` counts). Vector
  `if`/`while` conditions follow MATLAB: true iff nonempty and all
  elements nonzero. Logical builtins: `logical islogical any all and or
  xor not nnz true false` (`true(2,3)`, `any`/`all` column-wise with
  optional dim, `logical(NaN)` is an error like MATLAB)
- Cell arrays: `C = {1, 'a'; [1 2], @sqrt}` holds any type per cell;
  `C{1,2}` reads contents, `C(1,:)` a sub-cell, `C{3} = v` grows with
  `[]` cells (a fresh variable becomes a cell), `C(2) = {v}` writes
  whole cells with 1x1 broadcast, `C(2) = []` / `C(:,2) = []` deletes,
  `[C {3}]` / `[C; {3 4}]` concatenates (a bare element becomes a 1x1
  cell), transpose and mask sub-cells keep the type, `for` iterates
  over columns, and value semantics hold (`D = C; D{1} = 9` never
  touches `C`, nor does a function writing into its cell argument).
  Comma-separated lists expand like MATLAB: `[a,b] = C{:}`,
  `sprintf('%d%d', C{:})`, `[C{:}]`, `{0, C{:}, 3}`. Builtins:
  `cell(n)` / `cell(m,n)` / `cell([m n])`, `iscell`,
  `cellfun(@f, C)` / `cellfun(@f, C, D)` / `cellfun('length', C)`
  with `'UniformOutput', false` for non-scalar results, `cell2mat`
  (tiles contents, empty cells contribute nothing, a row of strings
  becomes one string) and `num2cell(A)` / `num2cell(A, 1|2)`.
  `size`/`length`/`isempty` understand cells, `size(A, dim)` works
  generally, `disp` shows `1x2 cell array` with `{[1]}    {'a'}`,
  and `sprintf` recycles over a cellstr. `{` glued to a value is
  content indexing; with a space (`[C {3}]`) it starts a new literal
- Structs: `s.name = 'ali'; s.score = 14` creates a struct (a fresh
  variable becomes one, a new field is appended), `struct('a', 1,
  'b', 'x')` builds from name-value pairs, and a cell value
  distributes into a struct array (`struct('a', {1,2,3}, 'b', 10)`
  is 1x3 with `b` replicated; `struct('a', {})` is 0x0 with field
  `a`; `struct('a', {{1,2}})` keeps the cell in the field).
  `S(3).x = 9` grows with `[]` fields, `S(2) = struct(...)` /
  `S(end+1) = S(1)` writes whole elements, `S(2) = []` deletes,
  `[S S]` / `[S; S]` concatenates (same field set, any order),
  transpose and `for` over columns work, and `S.x` over a struct
  array is a comma-separated list (`[a,b] = S.x`, `[S.x]`, `{S.x}`,
  `sprintf('%s-%s', S.name)`). Nested and dynamic fields
  (`s.a.b = 1`, `s.(name) = v`), indexed field targets
  (`s.x(3) = 3`, `s.c{2} = 2`, `C{1}.x = 5`) and multi-output field
  targets (`[s.y, t] = deal(2, 3)`, `[S.x] = deal(0)` writes every
  element) all assign copy-on-write, so value semantics hold
  (`T = S; T.x = 9` never touches `S`). Builtins: `struct`,
  `isstruct`, `fieldnames` (cellstr column), `isfield` (name or
  cellstr), `rmfield`, `orderfields` (alphabetical / cellstr /
  permutation / other struct), `structfun(@f, S)` with
  `'UniformOutput', false` for non-scalar results and struct
  arrays, `getfield` / `setfield` (element index and nesting),
  `struct2cell` / `cell2struct(C, fields, dim)` (fields along
  the first dimension; an MxN struct array with both dims > 1
  needs a 3-D cell and errors explicitly), dynamic field
  names `s.(expr)` on every path (read, write, comma list,
  `[s.(f)]`, `{s.(f)}`, object property and method), and `deal`. `disp` shows `struct with fields:` with `name: 'ali'`
  lines, or `1x3 struct array with fields:`; `size` / `length` /
  `isempty` and REPL `whos` (class `struct`) understand structs
- ND arrays: `zeros(2,3,4)` / `ones([2 3 4])` / `true(2,2,2)`
  (trailing singleton dims trimmed, MATLAB-style), page indexing
  `A(:,:,k)`, element `A(i,j,k)`, `end` per dimension, column-major
  linear indexing, collapsed trailing subscripts (`A(1,:)` of a
  2x3x4 is 1x12), growing assignment (`A(:,:,2) = page` on a fresh
  variable creates zero pages before it), deletion `A(:,:,1) = []`
  (also `A(:,2) = []` and linear `A(2) = []`), left-aligned implicit
  expansion (`A + page` broadcasts over pages), ND transpose swaps
  dims 1-2 only, and mask indexing. Builtins: `reshape` (column-major,
  one `[]` dimension inferred, size-vector form), `permute` /
  `ipermute`, `squeeze` (row vector becomes column), `cat(dim,...)` /
  `horzcat` / `vertcat`, `repmat` (incl. page tiling), `ndims`,
  `numel`, `isscalar` / `isvector` / `ismatrix` / `isrow` /
  `iscolumn`; `size` is ND-aware (`[m,n] = size(A)` absorbs trailing
  dims into `n`, `size(A,5)` is 1), `sum`/`mean`/`any`/`all` take an
  ND dim, `eye(m,n)` is rectangular. Cell/struct reshape, permute,
  squeeze, cat and repmat work in 2-D. `disp` prints MATLAB page
  blocks (`(:,:,1) = ...`), `whos` shows `2x3x4`. Matrix `*`/`/`/`^`,
  `inv` and `det` on ND are Persian errors pointing at `.*` or a
  2-D slice
- 1-based indexing, full: `A(1,2)`, row/column slices `A(2,:)` / `A(:,1)`,
  range slices `A(1:2,:)`, `end` anywhere (`A(end)`, `A(end-1,end)`,
  `v(2:end)`, `v(end:-1:1)`), column-major linear indexing, `A(:)`
  flatten, string slices `s(2:4)`, and indexed assignment with
  zero-growth (`A(2,:)=[...]`, `v(end+1)=x`); ranges `1:5`, `1:2:9`
- `for` / `while` / `if-elseif-else` with `end`, `disp`
- `switch`/`case`/`otherwise`: scalar numeric/logical or string
  switch, cell cases (`case {1,2}` matches any element), first match
  only with no fall-through, cases evaluated lazily in order, NaN
  matches nothing; a statement before the first `case` or a stray
  `case`/`otherwise`/`catch` is a Persian parse error
- `try`/`catch ME`/`end`: `ME` is a struct with `message`,
  `identifier` and `stack` (`stack.line`); `return` inside `try` is
  never caught. `error('msg')`, `error('taraz:bad','x=%d',v)`
  (sprintf formatting, `%%` is a literal percent) and `error(ME)`
  throw; `MException('id','msg',...)` builds without throwing and
  `rethrow(ME)` rethrows unchanged to an outer catch. Runtime
  failures caught this way carry identifier `taraz:runtimeError`
  and the bare message without its line prefix. `assert(cond
  [, 'id',] 'msg', ...)` throws when cond is false/empty.
  `warning('id:x','msg')` prints `Warning: msg` without stopping;
  `warning('off'/'on'/'query' [, id|'all'])` manages state (a
  specific `on` overrides `off,'all'`), returns the previous
  `identifier`/`state` struct when an output is requested, and
  `warning(s)` restores a saved state. `[msg,id] = lastwarn`,
  `lastwarn('')` clears; `ME = lasterror` is the last error struct
  (empty message/identifier when none). REPL entries for open
  `switch`/`try` blocks wait for their `end`
- User-defined functions: `function y = f(x) ... end`, multi-output
  `function [a,b] = f(x)` with `[a,b] = f(...)`, local scope, recursion,
  early `return`
- Nested functions: `function` inside a function, sharing the
  enclosing workspace's variables it uses (statically decided, the
  MATLAB rule) — siblings see each other's writes, parameters and
  outputs stay local, a nested name is invisible outside its parent
  and shadows a same-named top-level function inside it. `@nested`
  is a closure: the handle keeps the shared workspace alive after
  the parent returns (counter/accumulator pattern), independent per
  parent call; grand-nested functions share grandparent variables
  and can call uncles; an anonymous handle created beside a nested
  function still finds it later, while its captured variables stay
  frozen by value
- Anonymous functions and handles: `f = @(x) x^2`, `f(9)`, direct call
  `(@(x) x+1)(2)`, named handles `@sqrt`, captured variables frozen by
  value at creation (MATLAB semantics), handles passed as arguments
- `nargin` / `nargout`: inside a function they report the actual call
  (so default arguments and conditional extra outputs work); with a
  handle or name argument — `nargin(@(x,y) x+y)`, `nargout('dm')` — they
  report the declared counts, negative when the list ends in
  `varargin`/`varargout` (magnitude counts the special name too)
- Variable arguments: `function [a, varargout] = f(x, varargin)`
  collects every extra input into the 1xN cell `varargin` (1x0 when
  none came, so `isempty`/`length`/`numel` are the safe tests;
  name-value pairs and forwarding `g(varargin{:})` work), and the
  extra requested outputs come back from the cells of `varargout`
  (starts empty 1x0, `varargout{1} = v` grows it, `varargout = {a,b}`
  replaces it, unrequested cells are ignored, a requested cell never
  assigned is a Persian error). `varargin` must be the last input and
  `varargout` the last output — anywhere else is a parse error.
  Anonymous functions take `varargin` too (`@(x, varargin) ...`), a
  nested function reads its parent's `varargin` and can fill the
  parent's `varargout`, and `length` of any empty value is 0
- Classes: `classdef Point ... end` with `properties` (defaults
  evaluated fresh per object, `Access`/`GetAccess`/`SetAccess`
  public/private/protected, `Constant`, `Dependent` with
  `get.x`/`set.x` accessors, `Hidden`, and size/type validation
  `x (1,1) double = 0`, `name (1,:) char`), `methods` (constructor
  with `obj` pre-bound to the default object, instance methods
  `p.dist(q)` / `dist(p, q)` / bare `p.dist`, multi-output methods,
  private methods, operator overloading `plus`/`minus`/`mtimes`/
  `uminus`/`eq`/... with a default `eq`/`ne`) and
  `methods (Static)` (`Point.origin()`, unqualified inside the
  class). Value classes copy on write (`q = p; q.x = 9` never
  touches `p`, a function writing its object argument likewise);
  `classdef Counter < handle` is reference semantics (aliases and
  function arguments see `obj.n = obj.n + 1`, `==` is identity).
  Single inheritance (`classdef Circle < Shape`, superclass
  constructor `obj@Shape(...)`, overridden method via
  `label@Shape(obj)`, a subclass without a constructor passes its
  arguments up; multiple inheritance is a Persian error). Object
  arrays: `[p q]`, `arr(4) = p` growth with default objects,
  `arr(2) = []`, `[arr.x]`, `[arr.x] = deal(9)`, transpose,
  `reshape`/`cat`/`repmat`/`permute`/`squeeze`, `for` over columns.
  Builtins: `isa`, `class`, `isobject`, `properties`, `methods`,
  `isprop`, `ismethod` (object or class-name string);
  `fieldnames`/`isfield`/`getfield`/`setfield` accept objects.
  Destruction: `c = onCleanup(@task)` runs the task exactly
  once when the last reference goes (`clear c`, function exit
  even on error, reassignment, `delete(c)`; aliases keep it
  alive, a returned cleanup survives the call), a handle
  class `delete` method fires on `delete(obj)` and at scope
  exit for unreturned locals, `isvalid` then reports false
  and property/method access on the deleted object errors;
  a handle passed into a function is not destroyed by the
  callee. `clear` / `clearvars` (command and function form,
  `-except`, `all`/`global`/`functions`/`classes`/`import`)
  work in scripts as in the REPL,
  `disp` shows `Point with properties:` (dependent values
  included), a `disp` method overrides it, and `help('Point')` /
  `help('Point.dist')` list properties and methods. A private
  constructor plus a static factory works; nested functions and
  anonymous handles created inside a method keep its private
  access. `enumeration` members are singletons (`Color.Red`,
  `enumeration('Color')`), `events` on handle classes work with
  `addlistener`/`notify`, `classdef (Abstract)` with
  `methods (Abstract)` signatures and `properties (Abstract)`
  cannot be instantiated until a subclass implements every
  abstract member, and `classdef (Sealed)` / `methods (Sealed)`
  refuse subclassing/overriding. `classdef Box <
  matlab.mixin.Copyable` is a handle class with `copy(obj)` /
  `obj.copy()`: a shallow copy per element (handle-valued
  properties stay shared), and a protected `copyElement` may
  customise it via `copyElement@matlab.mixin.Copyable(obj)`.
  `subsref`/`subsasgn` overloading: the whole chain
  (`obj.x(2).y`, `obj.m(args)`, `obj{1}`, `obj.x = v`,
  `obj(1) = v`) reaches the method in one call with the
  MATLAB `s` struct array (`type`/`subs`, `:` as `':'`),
  indexing inside the class's own methods bypasses the
  overload, and `builtin('subsref', obj, s)` /
  `builtin('subsasgn', obj, s, v)` apply the default
  meaning for the cases a custom implementation does not
  change. Property validation
  `x (1,1) double {mustBePositive, mustBeInteger} = 1`,
  `c {mustBeMember(c, [1 2 3])}`, `r {mustBeInRange(r, 0, 10)}`
  runs on every assignment (indexed and `Dependent` set
  included), on the declared default and on `Constant`
  values; a typed default that breaks its own validator
  (the `0` of a `mustBePositive` scalar) is a construction
  error, a subclass redeclaration replaces the parent rule,
  and a custom validator `{myCheck}` / `{myCheck(x, ...)}`
  is a user function that rejects by throwing `error`.
  The same validators work in `arguments` blocks, which
  also gained `mustBeNonNan`/`mustBeNonzero`/
  `mustBeScalarOrEmpty`/`mustBeVector`/`mustBeTextScalar`/
  `mustBeNumericOrLogical`/`mustBeNonmissing`/`mustBeA`.
  Not yet: dynamic properties
- Set operations: `unique`, `union`, `intersect`, `setdiff`,
  `setxor` with MATLAB semantics — sorted by default, `'stable'`
  keeps first-appearance order, `'rows'` compares whole rows
  (lexicographic), and `unique` also takes `'first'`/`'last'`
  for which occurrence `ia` reports (default first, since
  R2012b). `[C,ia,ic] = unique(A)` gives `C = A(ia)` and
  `A = C(ic)` with `ic` shaped like `A` (ND included);
  `[C,ia,ib] = union/intersect/setxor(A,B)` and
  `[C,ia] = setdiff(A,B)` report first-occurrence indices in
  `C` order, a common value coming from `A` in `union`. Every
  `NaN` is distinct (kept, sorted last, never common), `-0`
  merges with `0`. Orientation: row in, row out for `unique`
  and `setdiff`; `union`/`intersect`/`setxor` are rows only
  when both inputs are. Cellstr inputs give a column cell,
  char strings work character by character, logical inputs
  stay logical (mixed with double they widen), and empty
  results keep MATLAB empty shapes (`unique([])` is 0x0,
  `intersect([1],[2])` is 1x0)
- Sorting and search: `sort` (first non-singleton dimension by
  default, `sort(A,dim,'descend')`, stable `[B,I]` with `B = A(I)`
  for vectors, NaN last ascending / first descending unless
  `'MissingPlacement'` pins it; cellstr, char and logical too),
  `sortrows` (lexicographic, `[B,I]` with `B = A(I,:)`, column
  keys with negative meaning descending, explicit direction or a
  cell of directions), `find` (column-major linear indices, row
  vector in gives row out, `find(X,n,'last')`, `[row,col,v]`
  column outputs, NaN counts as nonzero) and `ismember`
  (`[Lia,Locb]` shaped like `A`, `Locb` the lowest index in `B`
  or 0, `'rows'` for whole rows, NaN never a member, cellstr and
  char against cellstr included)
- Linear algebra: `eig` (`d = eig(A)` column, `[V,D] = eig(A)` with
  `A*V = V*D`; symmetric input gives real ascending eigenvalues and
  orthonormal `V`, complex pairs stay complex and print as `1i`;
  generalised `eig(A,B)` solves `A*V = B*V*D` -- symmetric-definite
  gives ascending real eigenvalues and B-orthonormal `V`, singular
  `B` gives `Inf` eigenvalues, `[V,D,W]` adds left eigenvectors and
  `'vector'` makes `D` a column), `eigs(A,k,sigma)` (k selected
  eigenvalues: `'largestabs'` default, `'smallestabs'`,
  `'largestreal'`..., a numeric shift for nearest, generalised
  `eigs(A,B,k)` and handle form `eigs(@afun,n,k)`, `[V,D,flag]`),
  `svd` (`s = svd(A)`, full `[U,S,V]` with `A = U*S*V'`, `'econ'`),
  `qr` (`[Q,R]`, single output is `R`, `'econ'`/`qr(A,0)`, pivoting
  `[Q,R,P]` with `A*P = Q*R` and `'vector'`), `lu` (`[L,U,P]` with
  `P*A = L*U`, two-output permuted `L` with `A = L*U`, single output
  the combined factor, `'vector'`), `chol` (`R'*R = A`, `'lower'`,
  `[R,p]` reporting the first non-positive-definite leading block
  instead of erroring; only the named triangle is read), matrix
  functions `expm`/`logm` (`[L,exitflag]`, flag 1 for a
  nonpositive real eigenvalue)/`sqrtm` (principal root, complex
  for a negative eigenvalue)/`funm(A,@sin)` (handle, name, or user
  function; `'exp'`/`'log'`/`'sqrt'` route to the exact
  algorithms), and the
  `linsolve(A,B,opts)` (`LT`/`UT`/`POSDEF`/`SYM`/`UHESS`/`RECT`/
  `TRANSA`, `[X,R]` reciprocal condition), `lsqminnorm(A,B[,tol])`
  (minimum-norm where `A\b` is basic), `mldivide`/`mrdivide` and
  page-wise `pagemldivide`/`pagemrdivide`, and the
  solve operator `A\b` (exact square solve, least squares when
  overdetermined, basic solution with at most m nonzeros when
  underdetermined, singular systems warn and return the
  least-squares solution; `.\` is element-wise; ND operands solve
  page-wise with trailing-dimension broadcast, and `B/A` goes
  through `(A'\B')'` so rectangular/singular right division gets
  the same treatment instead of an explicit inverse). Companions:
  `norm` (matrix 2/1/inf/`'fro'`, vector p-norm), `rank`, `pinv`,
  `cond` (Inf when singular), `diag` (extract/build, offset `k`),
  `trace`, `real`/`imag`/`conj`/`isreal`. Sparse matrices:
  `sparse(A)` / `sparse(i,j,v,m,n)` (duplicates sum, explicit zeros
  drop), `issparse`, `full`, `nzmax`, `nonzeros`, `speye`,
  `sprand`/`sprandn` (rng stream, density), `spdiags` build/extract;
  operators keep sparsity MATLAB-style (sparse*sparse sparse,
  sparse*full full, sparse+nonzero scalar full, `S\b` sparse only
  when both sides are), indexing/growth/deletion/concatenation and
  `.mat` round-trip preserve the pattern, display lists nonzeros as
  `(i, j) value`; `svds(A,k,'largest'/'smallest')` with flag and
  `qr` on sparse returns sparse Q/R/E. Iterative solvers:
  `pcg(A,b,tol,maxit,M,M2,x0)` (SPD), `gmres(A,b,restart,...)`
  and `bicgstab(A,b,...)` take a dense/sparse matrix or a handle
  `@(x) A*x`, a preconditioner `M` or pair `M1,M2` (`M = M1*M2`)
  and return `[x, flag, relres, iter, resvec]` (flag 0 converged,
  1 maxit, 2 singular preconditioner, 3 stagnation, 4 breakdown;
  gmres `iter` is `[outer inner]`). `'` is now the conjugate
  transpose and `.'` the plain one, and `inf`/`Inf`/`nan`/`NaN`
  are constants
- Interpolation and fitting: `interp1(x, v, xq)` (also
  `interp1(v, xq)` with implicit `x = 1:n`, decreasing `x`, matrix
  `v` column-wise, `xq` shape kept) with methods `'linear'`
  (default), `'nearest'` (ties to the larger sample), `'next'`,
  `'previous'`, `'pchip'`/`'cubic'` (shape-preserving Hermite),
  `'spline'` (not-a-knot cubic) and `'makima'` (modified Akima);
  outside the sample range the answer is NaN unless `'extrap'`
  extrapolates or a scalar fill value is given. Two-dimensional:
  `interp2(X, Y, V, Xq, Yq[, method[, extrapval]])` (also
  `interp2(V, Xq, Yq)` and refinement `interp2(V, k)`) with
  `'linear'`/`'nearest'`/`'cubic'`/`'spline'`/`'makima'`,
  `griddata(x, y, v, xq, yq[, method])` for scattered data
  (`'linear'` Delaunay, `'nearest'`, `'natural'` Sibson,
  `'cubic'` Clough-Tocher, `'v4'` thin-plate), callable
  `scatteredInterpolant` / `griddedInterpolant` objects with
  writable `Method`/`ExtrapolationMethod`/`Values` properties
  (value semantics, `.mat` round-trip), and `meshgrid`/`ndgrid`. `polyfit(x, y, n)`
  least-squares coefficients (highest degree first), `[p, S, mu]`
  with the error struct (`R`/`df`/`normr`) and centring/scaling,
  optional per-point weights, and a warning when the degree leaves
  the fit non-unique; `polyval(p, x)` / `[y, delta] =
  polyval(p, x, S, mu)`, plus `polyder`/`polyint`, `roots(p)`
  (column, complex pairs, constant gives `[]`), `poly(r)` /
  characteristic `poly(A)`, `[q, r] = deconv(b, a)` (inverse of
  `conv`), and `[r, p, k] = residue(b, a)` partial fractions
  with the inverse `residue(r, p, k)`. Splines in pp form:
  `spline(x, y[, xq])` (not-a-knot, clamped when `y` carries end
  slopes, vector-valued rows), `csape` end conditions
  (`'complete'`/`'second'`/`'variational'`/`'periodic'`),
  shape-preserving `pchip`, and `ppval`/`fnval`/`fnder`/
  `mkpp`/`unmkpp` on the pp struct. Chebyshev approximation:
  `f = chebfun(@(x) exp(x), [0 1])` doubles the degree until
  the coefficient tail reaches rounding level (DCT-I on
  Chebyshev-Lobatto points, tail trimmed), `f(x)` evaluates
  by Clenshaw, `sum(f)`/`mean(f)` integrate exactly from the
  coefficients, `diff(f)`/`cumsum(f)` return chebfuns,
  `length(f)` counts coefficients and `Domain`/
  `Coefficients`/`Degree` are read-only properties; a
  nonsmooth function on the domain (`abs(x)`) is an explicit
  error at degree 8192, never a silent poor fit — split the
  domain by hand. `chebfun(c, [a b], 'coeffs')` builds from
  coefficients and a third numeric argument fixes the
  degree. `[c, dom] = chebfit(x, y, n[, dom])` is the
  least-squares Chebyshev series (ascending coefficients,
  `chebval(c, x, dom)` evaluates it), and `chebpol(n, x)`
  is T_n(x) itself. Chebfuns save/load in `.mat`.
- Numerical calculus: `diff(X[, n[, dim]])` along the first
  non-singleton dimension (scalar diff is `[]`), `gradient(F)`
  same-size derivative (central interior, one-sided edges;
  `[FX, FY] = gradient(F, hx, hy)` for a matrix, scalar steps or
  coordinate vectors), `trapz(Y)` / `trapz(X, Y[, dim])`
  trapezoidal integral of sampled data (matrix column-wise) and
  `cumtrapz` its cumulative form (`Q(1) = 0`), `quad(@f, a, b[,
  tol])` adaptive Simpson with finite limits, and
  `integral(@f, a, b, ...)` adaptive Gauss-Kronrod with infinite
  limits and `'AbsTol'` / `'RelTol'` / `'Waypoints'` /
  `'ArrayValued'` options; vectorised and scalar-only integrands
  both work. Double integrals: `integral2(@f, xmin, xmax, ymin,
  ymax)` (ymin/ymax may be handles of x, infinite limits,
  `'Method'` `'auto'`/`'tiled'`/`'iterated'`), `quad2d` (adaptive
  tiling, finite limits) and legacy `dblquad(@f, ..., tol)`.
  Triple integrals: `integral3(@f, xmin, xmax, ymin, ymax,
  zmin, zmax)` with `ymin`/`ymax` handles of x and
  `zmin`/`zmax` handles of (x, y), `'Method'`
  `'auto'`/`'tiled'`/`'iterated'` and `'AbsTol'`/`'RelTol'`
  (`auto` tiles a finite box, iterates otherwise; an
  infinite limit goes through tensor Gauss-Legendre panels
  on the transformed unit cube, vectorised, instead of a
  million scalar nested-quadrature calls), and `quad3d`
  (finite limits, `'MaxFunEvals'`). Root finding: `fzero(@f, x0)` (Brent; scalar guess
  expands to a sign-changing bracket, or `fzero(@f, [a b])` with
  opposite signs at the ends) with `[x, fval, exitflag, output]`,
  and `fsolve(@f, x0)` (Levenberg-Marquardt, forward-difference
  Jacobian, equations need not equal unknowns) with
  `[x, fval, exitflag, output, jacobian]`; both take an
  `optimset(...)` options struct (`TolX`/`TolFun`/`Display`/
  `MaxIter`/`MaxFunEvals`/`FunValCheck`, `optimset('fzero')` /
  `optimset('fsolve')` for defaults, merge over an old struct) and
  extra arguments after the options are passed to the function.
  Optimisation: `fminsearch(@f, x0[, options, extra...])`
  (Nelder-Mead simplex, derivative-free, `x0` may be a matrix and
  keeps its shape), `fminbnd(@f, x1, x2[, options, extra...])`
  (golden-section search on an interval) and `fmincon(@f, x0, A, b,
  Aeq, beq, lb, ub, nonlcon, options, extra...)` (sequential
  quadratic programming; `A*x <= b`, `Aeq*x = beq`, bounds and a
  `nonlcon` returning `[c, ceq]` with `c <= 0`, `ceq = 0`, any of
  them `[]` to omit) with `[x, fval, exitflag, output, lambda,
  grad, hessian]`, `lsqlin(C, d, A, b, Aeq, beq, lb, ub, x0,
  options)` (constrained linear least squares
  `min 1/2 ||C x - d||^2`, problem-struct form too, with
  `[x, resnorm, residual, exitflag, output, lambda]`,
  feasibility decided exactly by LP, active-set KKT polish),
  `lsqnonneg(C, d[, options])` / `nnls(C, d)` (nonnegative
  least squares by Lawson-Hanson, same output shape, `lambda`
  the bound multipliers), `kalman(A, C, Q, R, y[, 'B', B, 'u',
  u, 'x0', x0, 'P0', P0])` (Kalman filter for
  `x_k = A x_{k-1} + B u_k + w`, `y_k = C x_k + v`, `y` columns
  are time steps; `[xhat, P, K, innov]` with covariance and
  gain pages, and `kalman(A, C, Q, R)` without `y` returns the
  steady-state `[K, P, Ppred]`), `kalmansmooth(...)` (RTS
  fixed-interval smoother, `[xs, Ps, xhat, P]`) and
  `quadprog(H, f, A, b, Aeq, beq, lb, ub,
  x0, options)` (quadratic programming `min 1/2 x' H x + f' x`,
  problem-struct form too; feasibility and, for positive
  semidefinite `H`, unboundedness decided exactly by LP,
  active-set KKT polish, `lambda` multipliers, an indefinite
  `H` gives the local minimum from `x0`) -- `lambda` holds the
  KKT multipliers
  (`lower`/`upper`/`ineqlin`/`eqlin`/`ineqnonlin`/`eqnonlin`),
  `exitflag` 1 is first-order optimality, 0 an exhausted budget and
  -2 no feasible point found; `optimset('fminsearch')` /
  `optimset('fminbnd')` / `optimset('fmincon')` give their
  defaults.
  Global optimisation on the `rng` stream (reproducible under
  `rng(seed)`): `ga(@f, nvars, A, b, Aeq, beq, lb, ub, nonlcon,
  IntCon, options)` (genetic algorithm, `gaoptimset` options,
  `[x, fval, exitflag, output, population, scores]`),
  `gamultiobj(@f, nvars, A, b, Aeq, beq, lb, ub, nonlcon,
  options)` for a vector-valued objective (NSGA-II:
  nondominated sorting, crowding distance, controlled elitism
  capped by `ParetoFraction`, constraint dominance; `x` rows are
  the Pareto set and `fval` their objective values) and
  `simulannealbnd(@f, x0, lb, ub, options)` (simulated
  annealing, `saoptimset`).
  ODEs: `[t, y] = ode45(@f, tspan, y0[, options, extra...])`
  (adaptive Dormand-Prince RK45; `ode23` is Bogacki-Shampine) --
  a two-element `tspan` returns every accepted step with `Refine`
  dense points, a longer `tspan` exactly those times, backward
  integration works, and one output is the `sol` struct
  (`x`/`y`/`yp`/`solver`/`stats`) that `deval(sol, t)` reads by
  cubic Hermite interpolation (`[y, yp] = deval(...)`). Options
  come from `odeset(...)` (`RelTol`/`AbsTol` scalar or vector,
  `MaxStep`, `InitialStep`, `Refine`, `Stats`, `NormControl`,
  `Events`, `OutputFcn`, `OutputSel`, merge over an old struct);
  an `Events` function `[value, isterminal, direction] = ev(t, y)`
  fills `[t, y, te, ye, ie]` and a terminal event ends the
  integration at the located zero, while an `OutputFcn` returning
  nonzero stops it. `ode15s` is the stiff solver (variable-order
  BDF, same interface, `Jacobian`/`Mass` in `odeset`);
  `ode23s` (SDIRK), `ode23t` (trapezoidal) and `ode23tb`
  (TR-BDF2) are the low-order stiff solvers with the same
  interface, simplified-Newton stages and step-doubling error
  control;
  `dde23(@f, lags, history, tspan[, ddeset(...)])` solves
  delay equations `y' = f(t, y, Z)` by the method of steps
  (history handle, constant, or an earlier `sol`);
  `pdepe(m, @pdefun, @icfun, @bcfun, xmesh, tspan)` solves
  1-D parabolic PDEs (slab/cylindrical/spherical) by
  conservative finite volumes in space and BDF in time, and
  `bvp4c(@ode, @bc, bvpinit([a b], y0)[, bvpset(...)])` solves
  two-point boundary value problems by collocation, returning the
  same `sol` struct for `deval`;
  `ellipticpde(f[, g[, nx[, ny[, xlim[, ylim]]]]][, 'Coefficient',
  a][, 'Reaction', c])` solves the elliptic equation
  `-div(a grad u) + c u = f` on a rectangle with Dirichlet
  boundary `u = g` by the five-point finite-difference scheme
  and a sparse direct solve (second-order; `f`/`g`/`a`/`c` are
  scalars, `@(x, y)` handles or grid matrices, `g` may be a
  `left`/`right`/`bottom`/`top` struct), returning
  `[u, x, y, info]`.
  Signal processing: `fft(x[, n[, dim]])` / `ifft(...)` (columns of
  a matrix, first non-singleton dimension of an ND array, zero-pad
  or truncate to `n`, `ifft(..., 'symmetric')` for a real result),
  `fft2(X[, m, n])` / `ifft2`, `fftn(X[, siz])` / `ifftn`,
  `fftshift` / `ifftshift` (optional `dim`), `conv(u, v[,
  'full'|'same'|'valid'])`, `filter(b, a, x[, zi[, dim]])` with
  `[y, zf]` final conditions for chunked filtering (direct-form II
  transposed, matrix columns are channels), and `nextpow2(n)` for
  power-of-two padding. Filter design: `fir1(n, Wn[, ftype[,
  window]])` (window method, Hamming by default, Wn normalised to
  Nyquist, odd order raised with a warning when the passband
  reaches Nyquist), `butter(n, Wn[, ftype[, 's']])` returning
  `[b, a]`, `[z, p, k]` or `[A, B, C, D]` by output count (analog
  with `'s'`, Wn in rad/s), `freqz(b[, a[, n|w[, fs|'whole']]])`
  for the response (bare call draws magnitude dB as text), and the
  `hamming` / `hann` / `blackman` windows (symmetric by default,
  `'periodic'` for spectral work). Spectral estimation:
  `pwelch(x[, window[, noverlap[, nfft[, fs]]]])` (Welch averaged
  periodogram, Hamming eight-segment default, one-sided PSD in
  Hz or rad/sample, `'twosided'`/`'centered'`/`'power'`),
  `periodogram(x[, window[, nfft[, fs]]])`, and
  `spectrogram(x[, window[, noverlap[, nfft[, fs]]]])` returning
  `[s, f, t, ps]`; bare calls draw the PSD / spectrogram as text.
  Wavelets: `[cA, cD] = dwt(x, 'haar'|'db2')` (or `dwt(x, LoD,
  HiD)`), `idwt(cA, cD, wname[, L])` (or reconstruction filters;
  `L` crops an odd-length signal back to size) and
  `[LoD, HiD, LoR, HiR] = wfilters(wname)` -- single level,
  whole-point symmetric extension, coefficient count
  `floor((n + lf - 1) / 2)`, exact reconstruction.
  Grayscale images: `A = imread('img.pgm')` (PGM/PPM P2/P3/P5/P6,
  uncompressed BMP 8/24/32-bit, PNG gray/RGB 8/16-bit
  non-interlaced; format sniffed from magic, colour converted by
  ITU-R BT.601 luma, result double in [0, 255]),
  `imwrite(A, 'img.png')` (`pgm`/`ppm`/`bmp`/`png`; values in
  [0, 1] scale by 255, others clip), and
  `imfilter(A, h[, 'full'][, 'replicate'|'symmetric'|'circular'|pad][, 'conv'])`
  -- correlation by default like MATLAB, `same` size and zero
  padding unless told otherwise, per page, unclipped double. Elementary `sin` / `cos` / `exp` are
  element-wise and complex-aware, so a tone is
  `x = cos(2*pi*f*t); Y = abs(fft(x))`
  Complex numbers: imaginary literals (`3+4i`, `2.5j`), shadowable
  `i`/`j` constants, `complex(a,b)`, `angle`, `unwrap`, `cplxpair`,
  and the element-wise `tan/asin/acos/atan/atan2/sinh/cosh/tanh/`
  `log/log2/log10/hypot/sign` family; `sqrt(-1)`, `log(-1)` and
  `(-1)^0.5` promote to complex like MATLAB, never NaN.
  Penalised regression: `B = ridge(y, X, k[, scaled])`
  (intercept first row, one column per penalty, columns
  standardised before penalising unless `scaled` is false) and
  `[B, FitInfo] = lasso(X, y[, 'Lambda', lam][, 'Alpha', a])`
  (elastic-net path by coordinate descent with warm starts,
  `FitInfo` with Intercept/Lambda/Alpha/DF/MSE/RSquared;
  default 100 geometric lambdas from the zeroing value).
  Factor analysis: `[lambda, psi, T, stats, F] = factoran(X, m)`
  (maximum likelihood by EM, varimax rotation by default,
  `stats` with loglike/dfe/chisq/p, regression scores) and
  `[B, T] = rotatefactors(A[, 'Method', 'quartimax'])`
  (Kaiser pairwise orthogonal rotation, `B = A*T`).
  Mixed model: `mdl = fitlme(y, group[, X])` (one-way random
  intercept, REML by default or `'FitMethod','ML'`, BLUP random
  effects, ICC, AIC/BIC).
  Multiple comparisons: `[c,m,h,gnames] = multcompare(stats)`
  after `anova1`/`anova2` (Tukey-Kramer by default; Bonferroni,
  Dunn-Sidak, LSD, Scheffe via `'CType'`).
  Survival: `[S,x,se,stats] = kmfit(t, censored)` (Kaplan-Meier,
  Greenwood se, log-log band) and `[b,logl,H,stats] =
  coxphfit(X, t, 'Censoring', c)` (Cox proportional hazards,
  Breslow partial likelihood and baseline cumulative hazard).
  Markov chains: `mc = dtmc(P)` (row-stochastic check,
  `'StateNames'`), `pi = asymptotics(mc)` (unique stationary
  distribution or an explicit error), `info = classify(mc)`
  (communicating classes, recurrent/transient/absorbing),
  `isergodic(mc)` (irreducible + aperiodic), `X = simulate(mc,
  numSteps, 'X0', x0)` (rng-stream path, numSteps+1 states) and
  `M = mfpt(mc)` (mean first passage, fundamental matrix).
  Probability: `rng(seed|'default'|'shuffle')` (struct round-trip;
  numpy PCG64 stream, not MATLAB's Mersenne Twister), `rand`/`randn`/
  `randi`/`randperm`, and normal/Poisson/exponential/uniform
  `pdf`/`cdf`/`inv`/`rnd` families (`normpdf` … `unifrnd`),
  element-wise with broadcasting and MATLAB defaults.
  Hypothesis tests: `tpdf`/`tcdf`/`tinv` and `chi2pdf`/`chi2cdf`/
  `chi2inv` distributions, `ttest` (one-sample, paired, per-column),
  `ttest2` (pooled and Welch), `chi2gof` (fitted normal or
  Edges/Expected) and `crosstab` independence test, with
  `'Alpha'`/`'Tail'`/`'Dim'`/`'Vartype'` name-value options.
  Regression and ANOVA: `fpdf`/`fcdf`/`finv`, `regress(y,X)`
  (`[b,bint,r,rint,stats]`, stats = `[R2 F p s2]`),
  `fitlm(X,y)` model struct (Coefficients table, Rsquared,
  RMSE) with `predict(mdl,Xnew)`, `anova1` (matrix columns or
  vector+group) and balanced `anova2(y[,reps])` with interaction
  when reps > 1; both return `[p,tbl,stats]`.
  Descriptive statistics: `std`/`var` (sample/population weight,
  `[v,m]=var`), `median`, `mode` (`[m,f]`), `prctile`/`quantile`/
  `iqr` (linear interpolation, vector percentiles), `skewness`/
  `kurtosis` (bias-correction flag), all with `dim`/`'all'`/
  `'omitnan'`; `cov` (matrix/pair/weighted, `'omitrows'`),
  `corrcoef` (`[R,P,RL,RU]` Fisher bounds, Rows options) and
  `corr` (Pearson/Spearman/Kendall with p-values). Discrete
  distributions: binomial, geometric (failures before first
  success) and hypergeometric `pdf`/`cdf`/`inv`/`rnd` families
  (`binopdf` … `hygernd`); continuous beta, gamma (shape/scale),
  lognormal and Weibull (scale/shape) families likewise
  (`betapdf` … `wblrnd`, endpoint densities by shape).
  Nonparametric tests: `signrank` (paired/one-sample), `ranksum`
  and `kruskalwallis`, exact by enumeration of the observed ranks
  (ties included) up to 50 observations, normal approximation
  with tie/continuity corrections beyond or on `'Method'`.
  `fitdist(x,'Normal'|'Exponential'|'Weibull'|'Gamma'|'Lognormal'|
  'Beta'|'Poisson'|'Uniform')` MLE fits returning a struct
  (ParameterValues/Params/NLogL/Mean/Variance), and `qqplot`
  (normal, two-sample, or against a fitdist struct) as ASCII
  text with the quartile reference line, `[q,y]` quantiles out.
  Monte Carlo: `montecarlo(f,n[,d])` estimates E[f(U)] with
  standard error and normal CI (`[est,se,ci,samples]`, vectorised
  d-by-n or scalar-per-replication), `bootstrp(nboot,fun,x)`
  nonparametric bootstrap with index matrix, and
  `lhsdesign(n,p)` Latin hypercube sample; all draw from the
  `rng` stream, so a seed makes a run reproducible.
- GLM: `glmfit(X,y,distr)` IRLS for normal/binomial/poisson/
  gamma/inverse-gaussian with canonical or named links,
  `fitglm` model struct (`predict` returns probabilities for
  logistic), `glmval(b,X,link[,stats])` with 95% bounds
- Clustering: `kmeans` (5 distances, k-means++/sample/cluster/
  matrix starts, replicates, empty-action), `pdist`/`pdist2`
  (10 metrics), `squareform`, `linkage` (7 methods, MATLAB
  1-based Z), `cluster`, text `dendrogram`, `cophenet`
- PCA: `pca` (coeff/score/latent/tsquared/explained/mu,
  NumComponents/Centered/Algorithm), `pcacov`, `pcares`
- Classification: `classify` (linear/diaglinear/quadratic/
  diagquadratic/mahalanobis, prior, posterior/coeff),
  `knnsearch`, `fitcknn` and CART `fitctree` model structs with
  `predict` label+score
- Multivariate: `mvnrnd`/`mvnpdf`/`mvncdf` (incl. rectangle),
  copulas Gaussian/t/Clayton/Gumbel/Frank via
  `copularnd`/`copulapdf`/`copulacdf`/`copulafit`/`copulastat`
- Multivariate process control: `hotellingt2` one/two-sample,
  `t2chart` Phase I/II, `mewma`
- Strings: `'a' + 'b'` concatenation (a scalar number formats in:
  `'n=' + 3`), `['ab' 'cd']`, escaped quotes (`'it''s'`),
  `==`/`~=` comparison, indexed assignment `s(2)='a'` / `s(end+1)='!'`,
  `for` over characters; `sprintf`/`fprintf` with `%d %f %g %e %s %c %%`,
  width/flags (`%05d`, `%-4s`), backslash-n escapes and format recycling
  over vectors (`sprintf('%d ', [1 2 3])`); `num2str`, `str2double`,
  `strcat`, `strcmp`/`strcmpi`, `lower`/`upper`/`strtrim`, and
  `length`/`size`/`isempty`/`ischar` on strings. A trailing `;`
  suppresses the printed result, like MATLAB
- String arrays: `"abc"` is a 1x1 string scalar (char `'abc'` stays
  1x3); `["a" "b"; "c" "d"]`, `<missing>` via `missing`/`strings`,
  element-wise `+` concatenation and comparisons, `string`/`char`/
  `cellstr`/`strlength`/`contains`/`startsWith`/`endsWith`/`count`/
  `erase`/`replace`/`split`/`join`/`strip`/`ismissing`, indexing,
  growth, deletion, `sort`/`unique`, `for`/`switch` over strings
- Tables: `T = table(x, y)` (variable names from the inputs,
  `'VariableNames'`/`'RowNames'`), `T.Var`, `T{:,'Var'}`,
  `T(rows, vars)` with masks and row names, assignment incl. new
  variables/rows and deletion, `sortrows` by name/direction,
  `head`/`tail`/`summary`, `addvars`/`removevars`/`renamevars`,
  `table2array`/`array2table`/`struct2table`/`table2struct`,
  `[T1 T2]`/`[T1; T2]`, `readtable`/`writetable` for CSV, Excel
  and JSON with per-column type inference. `timetable(times, x)`
  adds sorted datetime/duration row times (`TT.Time`,
  `TT.Properties.RowTimes`, subsets keep them) and
  `retime(TT, newTimes, method)` resamples with
  `'linear'`/`'previous'`/`'next'`/`'nearest'`/
  `'fillwithmissing'` or `'regular'` with a `'TimeStep'`
- Tall/datastore: `ds = datastore(files)` /
  `tabularTextDatastore` / `spreadsheetDatastore` with
  `ReadSize`/`SelectedVariableNames`, chunked `read`/`hasdata`/
  `reset`, `readall`, and lazy `t = tall(ds)` -- column access,
  element-wise arithmetic, row filtering, reductions and
  `sortrows` record operations and run only at `gather(t)`
  (reductions accumulate file by file); `preview(t)` gathers
  only the first rows, `height(t)` is NaN until gathered
- Dictionary: `d = dictionary(keys, values)` with value
  semantics and insertion order, `d(key)` read/write,
  `keys`/`values`/`entries`/`numEntries`/`isKey`/`remove`/
  `lookup` with fallback/`insert`, `configureDictionary` and
  `isConfigured`; string/char/double/datetime/categorical keys
- Categorical: `categorical(values[, valueset, catnames])` with
  `'Ordinal', true` rankings, `<undefined>` for unmatched values,
  `categories`/`countcats`/`isundefined`, `addcats`/`removecats`/
  `renamecats`/`reordercats`/`mergecats`/`setcats`, equality and
  ordinal comparison, `ismember`/`unique`/`sort` by category order,
  `double(C)` codes, categorical table columns
- Datetime/duration: `datetime(y,m,d[,H,M,S])`, text and `'now'`/
  `'today'`, datevec and `'ConvertFrom','datenum'`, `dt.Year`..
  `dt.Second`, `dt.Format`, `year`/`month`/`day`/`hour`/`minute`/
  `second`/`weekday`, `duration(H,M,S)` and
  `years`/`days`/`hours`/`minutes`/`seconds`/`milliseconds`,
  `dt + days(2)`, `dt2 - dt1`, `NaT`, array sort/min/max/diff/mean,
  `datenum`/`datevec`/`datestr` on datetimes, datetime table columns
- Line continuation `...`
- Readable Persian errors with line numbers (undefined variable,
  dimension mismatch, index out of range, syntax errors)
- Builtins: `zeros ones eye size length sum mean min max sqrt abs inv det
  round floor ceil mod`
- `arguments` blocks: size/class declarations with conversion
  (char<->string, logical<->double), positional defaults,
  name-value `opts.field` options (pairs or a struct),
  `mustBePositive`/`mustBeInteger`/`mustBeMember`/range and
  friends, `arguments (Output)` and `arguments (Repeating)`
- `global x` (one store shared by script, functions, nested
  functions and methods; unset reads `[]`) and `persistent c`
  inside a function (per function, per nested instance, starts
  `[]`; REPL `clear f` / `clear all` / `clear global` reset)
- Packages: `+pkg` folders (nested `+pkg/+sub`) on the search
  path (current folder first, then `addpath` order;
  `rmpath`/`path`/`which` too), qualified calls `pkg.f(x)` /
  `pkg.sub.f(x)`, package classes `pkg.Class(...)` with constants
  and statics `pkg.Class.K` / `pkg.Class.make()`, `import pkg.f`,
  `import pkg.*` and multi-imports (function-local imports stay
  local; explicit import beats wildcard; a variable shadows the
  package name), `@pkg.f` handles, `private/` functions callable
  only inside their package, subfunctions local to their file,
  and plain function/script `.m` files on the path running by
  name; an edited file reloads on the next call
- `containers.Map`: `m = containers.Map({'a'}, {1})`, `m('b') = 2`,
  sorted `keys`/`values`, `isKey`/`remove`, `m.Count`/`KeyType`/
  `ValueType`, `'UniformValues', false`, double keys, handle
  semantics (an alias shares writes)
- Built-in help for every builtin (636): `help` lists them grouped
  (matrix/number, string/printing, logical/mask, sets, sorting/search,
  linear algebra, interpolation/fitting, numerical calculus,
  signal/FFT, cell arrays, structs, ND arrays, classes/objects, functions,
  errors/warnings, IE toolbox, plotting,
  file/time), `help sqrt` (command syntax, also inside a function
  body) and `help('sqrt')` print the signature, a Persian
  explanation and a runnable example, `s = help('sqrt')` returns the
  text instead of printing, and `help(@cpm)` takes a handle. A user
  function's help shows its signature; an unknown topic is a Persian
  error suggesting the closest known name. The test suite asserts
  the help keys match the builtin set exactly and runs every
  example, so a new builtin without help fails. Python API:
  `builtin_help(name)`, `BUILTIN_HELP`
- CSV/text/Excel/JSON I/O: `A = readmatrix('data.csv')` (also
  `.xlsx` with `'Sheet'`, and numeric `.json`) reads a numeric
  matrix; `writematrix(A, file)`, `writecell(C, file)` and
  `C = readcell(file)` write/read CSV and `.xlsx` (stdlib zip+XML,
  shared/inline strings, sparse cells; NaN = empty cell, Inf in
  Excel is an error); `jsonencode`/`jsondecode` use MATLAB shapes
  (row vector flat, column nested, struct = object, NaN/Inf =
  null).
  The delimiter (comma, semicolon, tab, pipe, whitespace) is
  auto-detected by field-count consistency, so a semicolon file with
  decimal commas (`1,5;2,5`) reads correctly; leading all-text rows
  are treated as headings and skipped, empty or text cells inside the
  data become `NaN`, ragged rows are padded with `NaN`, and quoted
  fields, BOM and CRLF are handled. Name-value options:
  `'Delimiter'` (a character or `'comma'`/`'semicolon'`/`'tab'`/
  `'space'`/`'pipe'`), `'NumHeaderLines'`, `'DecimalSeparator'`
  (`'.'` or `','`) and `'Range'` (`[r1 c1 r2 c2]`, 1-based, applied
  to the parsed matrix). An empty or headings-only file gives `[]`;
  a missing file is a Persian error naming the path. Python API:
  `read_matrix(path, delimiter, num_header_lines, decimal_separator,
  data_range)`. `disp` prints `NaN`/`Inf`/`-Inf`
- ASCII plotting: `plot(y)`, `plot(x,y)`, `plot(x,Y)` (one series per
  column of `Y`), several `x,y` pairs, each optionally followed by a
  MATLAB style string (`'o'` markers only, `'-o'`, `'--'` dashed,
  `':'` dotted; colour letters accepted and ignored). Points are
  markers (`* o x + #` cycling per series) joined by `.`
  interpolation on a 61x17 canvas with min/mid/max y ticks and min/max
  x ticks; `NaN` is a gap, infinite values are rejected.
  `saveas('fig.svg'|'fig.pdf'[,w,h])` / `exportgraphics` /
  `print('fig.svg','-dsvg')` / `print('fig.pdf','-dpdf')` write
  the same figure as standalone vector SVG or one-page vector
  PDF (5 ticks/axis, per-series colour, dash styles, markers,
  NaN breaks, subplot panels); the figure stays current
  afterwards. PDF text uses the standard fonts, so non-Latin
  (Persian) text becomes `?` there (COMPAT D19) — take SVG
  for Persian labels.
  `title`/`xlabel`/`ylabel` (ylabel drawn vertically),
  `hold('on'/'off')`, `grid('on'/'off')` and `clf()` work in MATLAB
  order: the figure is collected and printed at program end, or when
  a fresh `plot` replaces it without `hold`. Python API:
  `ascii_plot(series, width, height, title, xlabel, ylabel, grid)`
- Textual App Designer UI in the REPL: `fig = uifigure('Name',...)`
  with `uibutton` (push/state), `uilabel`, `uieditfield`
  (text/numeric), `uislider`, `uidropdown`, `uicheckbox` and
  `uitextarea` controls, validated name-value properties
  (`Text`/`Value`/`Limits`/`Items`/`Enable`/`Visible`/`Position`),
  handle semantics (aliases share the object, `delete(fig)`
  invalidates the subtree, `isvalid` reports it), text rendering
  via `uishow(fig)`/`disp(fig)`, and headless user simulation:
  `uiclick(btn)` fires `ButtonPushedFcn`, `uichange(obj,v)` fires
  `ValueChangedFcn` with `evt.PreviousValue`/`evt.Value` (direct
  `obj.Value = v` fires nothing, as in MATLAB)
- Parallel loop: `parfor i = 1:n ... end` (and the
  `parfor (i = 1:n, workers)` form) runs serially in index order
  under MATLAB's classification rules, checked statically before
  the first iteration: sliced writes `A(i)`/`A(:,i)`/`C{i}`,
  reduction variables (`s = s + x`, product, `min`/`max`,
  concatenation), temporaries assigned before use on every path,
  broadcast reads. Cross-iteration dependence (`A(i) = A(i-1)`,
  fixed-index writes, reading a temporary before assignment) is
  an error, never a silent serial answer; the range must be
  consecutive increasing integers and the loop variable is
  restored afterwards.
- Graphical profiler: while `profile on`, call edges
  (parent/child, counts, total time) are recorded and exposed as
  `profile('info').CallTree`; `profileflame('flame.svg')` (or
  `profile('flame','flame.svg')`) writes an SVG flame graph
  (width = time share, depth = call stack, `all` root at the
  bottom, recursion marked `(recursive)` instead of unfolding)
  and returns the path plus an info struct.
- AST cache: repeated `run_source`/`eval`/`run`/`publish` of the
  same source reuses the parsed program (bounded LRU, 256 entries;
  parse errors never cached; the REPL bypasses it so redefinition
  keeps fresh semantics). `astcache()` reports
  size/capacity/hits/misses/evictions, `astcache('clear')` empties
  it. Measured phase 137: parsing a 200-line source fresh took
  13.3 ms median, cached 0.00036 ms; execution still dominates a
  full run, so the saving is the parse step only.
- Parser fuzz + differential references: `fuzz_parser.py` feeds
  seeded token soup, mutated snippets and raw characters and
  requires every failure to be a language error (it found and
  phase 135 fixed end-of-input, bare-`@` and deep-nesting
  crashes); `differential.py` checks 60 hand-computed recorded
  values in `reference_cases.json` (phase 136; it caught
  `-2^2` precedence and variable-shadows-builtin indexing).
- Regular expressions: `regexp`/`regexpi` with MATLAB output
  specifiers (`match`, `tokens`, `tokenExtents`,
  `matchExtents`, `start`, `end`, `split`, `names`, combinable
  for several outputs), `once`/`ignorecase`/`dotall`/
  `lineanchors` flags, named groups `(?<name>...)`, POSIX
  classes and `\<`/`\>` anchors; `regexprep` expands
  `$1`..`$n`/`${name}`/`$0`/`$$` and supports `preservecase`;
  `regexptranslate('escape'|'wildcard', s)`. String-array and
  cellstr inputs keep per-element results.
- Bitwise and base conversion: `bitand`/`bitor`/`bitxor`/
  `bitcmp`/`bitget`/`bitset`/`bitshift` element-wise with
  implicit expansion; double input reads as uint64 unless an
  assumedtype (`'uint8'`..`'int64'`) fixes width and sign
  (signed right shift is arithmetic, overflow bits drop).
  `dec2bin`/`bin2dec`/`dec2hex`/`hex2dec`/`dec2base`/`base2dec`
  convert bases 2..36; several values give a column cellstr
  (no char matrix) and invalid digits or negative input error.
- Live Script / figure files: `run('script.mlx')` executes the
  code paragraphs of a MATLAB Live Script (zip package,
  `matlab/document.xml`, style `code`; prose never runs) and
  `mlxcode('script.mlx')` returns that code as text.
  `savefig('fig.fig')`/`savefig(h,'fig.fig')` writes a figure
  (panels, series, titles, labels, grid, legend) in Taraz's own
  TARAZ-FIG format and `openfig('fig.fig')` restores it exactly;
  `openfig` also reads MATLAB `.fig` files in the older MAT
  format (axes + line series + title/labels via the hgS tree,
  other graphics objects skipped) and reports HDF5 v7.3 files
  instead of misreading them.
- Publishing: `publish('script.m'[, options])` renders a script
  as an HTML report (`%%` section headings, `%` prose, code blocks
  run in a fresh workspace, per-section printed output and inline
  SVG figures; a run error is embedded in its section and stops
  evaluation). Options: `outputDir` (default `html/` or `pdf/`
  beside the script), `showCode`, `evalCode`, `codeToEvaluate`,
  `title`, `format` ('html' default, or 'pdf' for a paginated
  A4 report with vector figures), or one options struct;
  returns the path.
- Scripting: C-style file handles (`fopen`/`fclose`/`fgetl`/
  `fgets`/`feof`/`frewind`/`ftell`/`fseek`/`fread`/`fwrite`,
  `fprintf(fid, ...)`; fid from 3, -1 on failure), path tools
  (`dir` struct listing, `ls`, `pwd`/`cd`, `mkdir`/`rmdir`,
  `delete`, `exist` with MATLAB codes, `fileparts`, `fullfile`,
  `filesep`/`pathsep`, `tempdir`/`tempname`, `getenv`), serial
  dates (`now`/`date`/`clock`, `datestr`/`datenum`/`datevec` with
  `datenum(2000,1,1) = 730486`, `pause`), and `run('script.m')` /
  `eval('code')` in the current workspace.
- Interactive REPL (`python3 mr.py` with no file, or `--repl`):
  variables and user functions persist across entries, assignments
  echo MATLAB-style (`x =` then the indented value) unless ended
  with `;`, and a bare expression lands in `ans`. Multi-line
  `for`/`if`/`while`/`function` blocks, unclosed brackets, trailing
  operators, `...` continuations and unterminated strings keep the
  prompt waiting instead of erroring; a stray `end` errors at once.
  Errors are reported in Persian and never end the session; Ctrl-C
  cancels a half-typed entry or a running one, Ctrl-D / `exit` /
  `quit` leaves. History (up-arrow recall, Tab completion of
  variables/functions/builtins) persists in `~/.taraz_history`
  (override with `TARAZ_HISTORY`), capped at 1000 entries with
  consecutive duplicates dropped; piped input runs quietly without
  banner or prompts and does not touch the history file. Session
  commands: `who`, `whos`, `clear`, `clear x`, `clear all`, `clc`,
  `history`. A `plot` entry waits so `title` can follow as its own
  entry; the figure prints before the next ordinary entry, on
  `exit`, or at once with `drawnow()` (also usable in scripts).
  Python API: `ReplSession.feed(line)`, `repl_incomplete(src)`,
  `run_repl(...)`
- Loop speed, measured not guessed (`python3 bench.py`, median of
  7 interleaved runs of the old and new interpreter in one process,
  parse + run, results checked against closed forms): scalar
  `for` sum 1..100000 388.4 -> 204.0 ms (1.90x), scalar `while`
  1..50000 581.4 -> 187.2 ms (3.11x), indexed assign
  `a(i)=i*i` over 20000 487.6 -> 141.6 ms (3.44x), indexed read
  `s=s+a(i)` over 20000 185.7 -> 92.9 ms (2.00x), user-function
  call in a 20000 loop 269.4 -> 177.1 ms (1.52x), vectorized
  `sum(1:1000000)` unchanged at 6.1 ms. Fresh bench (phase 93,
  median of 5 on this shared-CPU machine, so absolute numbers
  move between runs): scalar `for` 1..100000 370.4 ms,
  vectorized `sum(1:1000000)` 13.4 ms, `mean(a,'omitnan')` over
  1000000 17.0 ms, `cumsum(1:1000000)` 38.9 ms, `sum(A,1)` on
  1000x1000 6.8 ms -- per element the vectorized sum is about
  276x the scalar loop (370.4 ms/1e5 against 13.4 ms/1e6).
  `sum`/`mean`/`prod` take dim, vecdim `[1 2]`, `'all'` and
  `'omitnan'`/`'includenan'`; `cumsum`/`cumprod` take dim,
  `'omitnan'` and `'reverse'`; every reduction is a single
  numpy call, no Python element loop. The wins: simple scalar
  expressions evaluate as Python floats without intermediate 1x1
  arrays or dispatch layers, `for i = a:step:b` iterates without
  materialising the range vector, scalar index reads compute the
  column-major position directly, and indexed assignment writes
  in place only when no other variable, captured handle or pending
  figure can observe the array (MATLAB value semantics are tested:
  aliases, transpose views, function arguments, captures and
  plotted data never change). Anything outside the fast paths
  falls back to the general evaluator unchanged. `tic`/`toc`
  (also `tic()`/`toc()`, `t = tic; toc(t)`) time code inside the
  language; `toc` before `tic` is a Persian error. `bench.py`
  repeats each case after a warmup and refuses to report a timing
  for a wrong result
- IE toolbox, callable from the language and as Python API
  (`ie_eoq`, `ie_rop`, `ie_epq`, `ie_mm1`, `ie_linprog`, `ie_cpm`,
  `ie_pert`, `ie_movavg`, `ie_expsmooth`, `ie_xbarr` in `mr.py`):
  - `eoq(D,S,H)` → Q* = sqrt(2DS/H)
  - `[r,ss] = rop(d,L)` → reorder point `r = d*L` for constant demand
    (`d` per period, lead time `L` in the same periods), safety stock
    `ss = 0`; `[r,ss] = rop(d,L,sigma,z)` → variable demand with
    per-period standard deviation `sigma` and service factor `z`
    (constant lead time, independent periods):
    `ss = z*sigma*sqrt(L)`, `r = d*L + ss`. Single output is `r`.
    Negative inputs are rejected
  - `[Q,Imax,TC] = epq(D,S,H,p,d)` → economic production quantity:
    `Q = sqrt(2DS/(H*(1-d/p)))`, peak inventory `Imax = Q*(1-d/p)`,
    annual setup+holding cost `TC = (D/Q)*S + (Imax/2)*H` (`D`,`H` per
    year; production rate `p` and demand rate `d` in the same units).
    Single output is `Q`. Requires `p > d`
  - `[Q,Imax,Smax,TC] = eoqshort(D,S,H,B)` → EOQ with planned
    backorders (`B` backorder cost/unit/year):
    `Q = sqrt(2DS/H*(H+B)/B)`, `Imax = Q*B/(H+B)`,
    `Smax = Q*H/(H+B)`, annual cost `TC`; tends to plain `eoq`
    as `B` grows. `[T,Q,TC] = eoqjoint(D,S,s,H)` → joint
    replenishment under a common cycle (`S` major setup, `s`
    per-item minor setups): `T = sqrt(2(S+sum(s))/sum(D.*H))`,
    `Q = D*T`. `[T,Q,cost,info] = elsp(d,S,h,p)` → economic lot
    scheduling on one machine: `'common'` cycle (default),
    `'independent'` EPQ lower bound, `'rotation'` with
    `'SetupTime'` fitting setups into the cycle.
    `[sched,makespan,gantt,info] = jobshop(machines,times)`
    → job-shop dispatch scheduling (`'Rule'` spt/lpt/fifo/
    mor/mwr/lwr/edd/slack, `'Due'`, `'Release'`), sched rows
    `[job op machine start finish]`, text gantt per machine.
    `[assign,expLoad,overload,info] =
    slinebal(mu,sigma,pred,cycle)` → stochastic line
    balancing: RPW balance on `mu` (or `'Assign'`), then
    simulated synchronous cycles (`'Reps'`, `'Distribution'`
    normal/lognormal) with overload probabilities, service
    level and throughput. `[Se,S,safety,info] =
    multiechelon(mu,sigma,lead,h)` → serial multi-echelon
    echelon base stock (Clark-Scarf, `'Service'`/`'Z'`,
    `'Review'`), installation stocks and echelon holding
    cost.
    `[policy,value,info] = dynprice(capacity,periods,prices,probs)`
    → finite-horizon dynamic pricing by exact DP (optimal
    price per periods/capacity remaining, bid price), with
    `'ShowProb'`/`'DeniedCost'` choosing the overbooking
    limit. `[L,W,lambda,info] = bcmp(gamma,P,mu,types)` →
    open multiclass BCMP product-form network (FCFS/PS/IS/
    LCFS-PR nodes, per-class traffic, mean numbers and
    sojourn times). `[b,alpha,beta,info] = phm(times,X)` →
    Weibull-baseline proportional-hazards fit by maximum
    likelihood with `'Censoring'`; `[T,g,info] =
    phmpolicy(alpha,beta,eta,cp,cf)` → cost-optimal
    age-replacement threshold under that life distribution
    (`T = Inf` when preventive replacement never pays).
    `[open,assign,total,info] = facloc(fixed,cost)` → exact
    fixed-charge facility location (binary program, HiGHS):
    `'Demand'` weights serving cost and load, `'Capacity'`
    caps each open facility, `'MaxOpen'` caps openings;
    every customer single-sourced.
    `[tbl,stats,daily] = agentsim(days,demandMean,leadTime)`
    → agent-based warehouse simulation: retailer agents with
    order-up-to/reorder-point policies, a warehouse agent
    with finite stock and FIFO backorder queue, Poisson/
    normal/constant demand from the rng stream, fill rate
    and holding/shortage/ordering costs.
    `[Q,cf,eshort,eleft,ecost] =
    newsvendor(mu,sigma,cu,co)` → normal-demand newsvendor:
    critical fractile `cf = cu/(cu+co)`,
    `Q = max(0, mu+sigma*norminv(cf))`, expected shortage,
    leftover and cost from the normal loss function
  - `[f,mae,rmse] = movavg(demand,k)` → simple moving-average
    forecast: `f` holds the one-step forecasts for periods
    `k+1 .. n+1` (so `f(end)` is next period, the mean of the last
    `k` demands, oldest first in `demand`); `mae`/`rmse` score the
    forecasts for already-observed periods (NaN when `k == n`).
    `k = 1` is the naive forecast. Column demand gives column `f`
  - `[f,mae,rmse] = expsmooth(demand,alpha)` → simple exponential
    smoothing, `alpha` in (0, 1]: `F(t+1) = alpha*demand(t) +
    (1-alpha)*F(t)`, seeded `F(2) = demand(1)`; `f` covers periods
    `2 .. n+1`, `f(end)` is next period. `alpha = 1` is naive;
    smaller `alpha` smooths more and lags a trend. Negative demand
    is rejected by both
  - `mm1(lambda,mu)` → `[rho L Lq W Wq]` (raises if lambda >= mu)
  - `mmc(lambda,mu,c)` → `[rho L Lq W Wq P0 Pw]` M/M/c steady state
    (Pw is the Erlang-C delay probability); `mg1(lambda,mu,varS)`
    → M/G/1 by Pollaczek-Khinchine (varS = 0 is M/D/1);
    `mmck(lambda,mu,c,K)` → finite-capacity M/M/c/K with blocking
    probability (offered rho may exceed 1); `erlangb(A,c)` /
    `erlangc(A,c)` blocking/delay probabilities;
    `[tbl,Ltot,Wtot] = jackson(gamma,P,mu[,c])` → open Jackson
    network: traffic equations solved, each node an M/M/c, tbl
    rows `[lambda rho L Lq W Wq]`
  - `[rel,rec,proj,gross] = mrp(demand,bom,lead,onhand[,lot])` →
    multi-level MRP explosion in low-level-code order (`bom(i,j)`
    units of `j` per unit of `i`; a parent release in period `t`
    is component gross in period `t`; `lot` > 1 rounds receipts
    up to a fixed-lot multiple, default lot-for-lot; releases
    before period 1 clamp into period 1).
    `[load,util,overload,info] = rccp(mps,bill,capacity)` →
    rough-cut capacity (load = bill' * mps, `'Efficiency'`);
    `crp(orders,routing,offset,capacity,'Setup',S)` → detailed
    CRP with load offset before the due period and pre-horizon
    load accumulated into period 1 (`info.PreHorizonLoad`).
    `[assign,loads,eff,idle,minSt] = linebal(times,pred,cycle)` →
    assembly-line balancing by ranked positional weight;
    `takt(available,demand)` → cycle time the line must meet
  - `[seq,Cmax,tbl,idle] = johnson(p1,p2)` → Johnson's rule for
    the two-machine flow shop (table rows
    `[job p1 p2 start1 finish1 start2 finish2]`);
    `[seq,tbl,metrics] = jobsched(p,d[,rule])` → single-machine
    sequencing (`'spt'` default, `'edd'`, `'fcfs'`, `'lpt'`,
    `'slack'`) with tardiness table and
    `[makespan meanFlow meanTard maxTard nTardy]`;
    `gantt(p)` / `gantt(start,finish)` → text Gantt chart
    string (`J1 |###..`, one char per time unit up to width 60)
  - `[X,total,slack] = transport(cost,supply,demand)` →
    transportation problem (LP/HiGHS); unbalanced problems are
    balanced with a zero-cost dummy and `slack` reports
    `[excessSupply unmetDemand]` instead of hiding it.
    `[pairs,total,assign] = assignment(cost[,'max'])` → Hungarian
    assignment; rectangular matrices fully assign the smaller
    side, unassigned rows get 0 in `assign`
  - `[x,fval,exitflag,output] = intprog(f,intcon,A,b[,Aeq,beq,lb,ub])`
    (alias `intlinprog`) → mixed-integer LP (HiGHS branch-and-bound
    via scipy `milp`, presolve off — this build's presolve returns
    a wrong optimum on `max x+y, 2x+2y<=5`, only `x` integer);
    `intcon` lists integer variables (`'all'`/`[]` allowed), `[]`
    omits a block, `lb` defaults to 0; exitflag 1/-2/-3 =
    optimal/infeasible/unbounded
  - `[tbl,stats,log] = desqueue(interarrival,service[,servers,capacity])`
    → discrete-event FIFO queue on an event calendar (departures before
    arrivals at one instant); `tbl` rows `[customer arrival start
    departure wait system server]`, `stats` exact time averages
    (meanWait/meanQueue/meanInSystem/utilization/throughput/lost/...),
    `log` the event diary. `desqueue('mm1',lambda,mu,n)` /
    `desqueue('mmc',lambda,mu,c,n)` draws exponential trace from the rng
    stream (reproducible under `rng(seed)`); a full system loses the
    arrival (NaN row, counted in `stats.lost`)
  - `[dist,path,pred] = dijkstra(W,s[,t])` → shortest paths from `s`
    (0/`Inf` = no edge, negative weights rejected); `[D,nxt] = floyd(W)`
    → all-pairs Floyd-Warshall, negative edges allowed, negative cycle
    an error, `nxt` rebuilds paths; `[cost,path,f] = dynprog(C)` →
    staged-network DP by backward recursion (`Inf` = no move, zero is a
    real cost); `[best,items,weight] = knapsack(w,v,capacity)` → 0/1
    knapsack DP over capacity; `[flow,F,cs,ct] = maxflow(C,s,t)` →
    Edmonds-Karp max flow with min-cut partition (`cs`/`ct` cut
    capacity equals `flow`); `[T,total,edges,ncomp] = mst(W)` →
    Kruskal minimum spanning tree/forest (undirected reading of
    `W`); `[tour,len] = tsp(W)` / `tsp(P,'coords')` → NN +
    relocate/swap/2-opt heuristic tour, closed from city 1;
    `[tbl,makespan,profile,info] = rcpsp(dur,P,demand,cap[,rule])`
    → serial-SGS resource-constrained scheduling, five priority
    rules (`lft`/`mtslk`/`grpw`/`lpt`/`spt`, `best` tries all);
    `[sites,cost,assign,loads] = pmedian(D,p[,w])` → p-median
    facility location (exact enumeration when C(n,p) <= 20000,
    else greedy-add + Teitz-Bart swaps); `[loc,cost] = weber(P[,w])`
    → single-facility Weber location by Weiszfeld iteration;
    `[tbl,rho] = priqueue(lambda,mu[,mode])` → M/M/1 priority
    queue, Cobham nonpreemptive or preemptive-resume, `tbl` rows
    `[class lambda mu rho Wq W Lq L]`; `row = vacqueue(lambda,mu,
    vacMean[,vacVar])` → M/M/1 multiple server vacations,
    `[rho Wq W Lq L residualVacation]`;
    `[T,g,gFail,R] = agerep(eta,beta,cp,cf)` → Weibull
    age-replacement optimum (`T=Inf` when it cannot pay);
    `[T,cost,tbl] = grouprep(N,f,cGroup,cInd)` → group/block
    replacement by the renewal equation;
    `[s,S,cost,expInv,expBack] = sspolicy(lambda,L,K,h,p)` →
    exact optimal (s,S) under Poisson demand and backorders
    (inventory position uniform on {s+1..S});
    `[S,cost,safety,expShort,avgInv] =
    periodicrev(mu,sigma,R,L,K,h,p)` → periodic-review
    order-up-to level, normal demand, protection interval R+L;
    `[x,obj,tbl,info] = robustopt(C,A,b,lb,ub,'Criterion',...)`
    → scenario-robust LP (minmax / expected / CVaR / minmax
    regret, per-scenario cost and regret table);
    `[plan,total,tbl,info] = prodplan(demand,regCap,otCap,
    regCost,otCost,holdCost,...)` → aggregate production
    planning with overtime, subcontracting and priced backlog;
    `[routes,total,tbl,info] = vrp(D,demand,capacity,...)` →
    capacitated vehicle routing by Clarke-Wright savings with
    2-opt/relocate/swap polish;
    `[assign,cost,tbl,info] = qap(F,D,...)` → quadratic
    assignment facility layout (exact to 8 facilities,
    greedy + pairwise-swap descent above);
    `[seq,makespan,tbl,info] = flowshop(P,...)` →
    permutation flow-shop by NEH + insertion polish
    (or CDS Johnson subproblems);
    `[assign,loads,eff,idle,info] = ulinebal(times,pred,
    cycle,...)` → U-shaped line balancing with crossover
    stations and parallel-station replication;
    `[tbl,X,info] = gordonnewell(P,mu,N[,c])` → closed
    Gordon-Newell queueing network, exact Buzen convolution
    (visit ratios, multi-server and delay nodes, bottleneck);
    `[R,paths,cuts,info] = relnet(edges,rel,source,sink,...)`
    → two-terminal network reliability: minimal paths/cuts,
    exact factoring, Birnbaum importance, shared components;
    `[rpn,rank,tbl,info] = fmea(S,O,D,...)` → FMEA risk
    priority numbers with severity action rule;
    `[pTop,cuts,info] = fta(spec)` → fault tree with AND/OR/
    vote gates, repeated basic events, minimal cut sets;
    `[eff,lambda,slackIn,slackOut,info] = dea(X,Y,...)` → data
    envelopment analysis (CCR/BCC, input/output orientation,
    slack stage flags weak efficiency, frontier targets);
    `[protection,limits,info] = revmgmt(cap,fares,mu,sigma,...)`
    → nested fare-class protection (Littlewood / EMSR-a /
    EMSR-b) and booking limits; `[limit,profit,info] =
    overbook(cap,showProb,fare,deniedCost)` → optimal
    overbooking limit by exact marginal profit
  - `[ev,choice,tbl] = dectree(kind,parent,prob,payoff)` →
    decision-tree rollback (kind 0 terminal / 1 decision /
    2 chance, parent 0 = root); `[ev,best,evpi,eol] =
    emv(payoff,prob)` → expected value, EVPI and expected
    opportunity loss; `[w,lambdaMax,CI,CR] = ahp(A)` → AHP
    principal-eigenvector weights with Saaty consistency ratio
  - `[parm,meanLife] = wblfit(times[,cens])` → Weibull MLE
    (`parm = [eta beta]`, cens 1 = right-censored);
    `[R,hazard,pdf] = wblrel(t,eta,beta)` → survival, hazard rate
    and density; `[m,lambda] = mtbf(totalTime,failures)` or
    `mtbf(times)`; `[A,U] = avail(mtbf,mttr)` → steady-state
    availability; `sysrel(R,'series'|'parallel'|k)` → system
    reliability incl. exact k-out-of-n
  - `[tbl,pbar] = pchart(d,n)`, `[tbl,lim] = npchart(d,n)`,
    `[tbl,lim] = cchart(c)`, `[tbl,ubar] = uchart(d,n)` →
    attribute control charts (3-sigma limits, variable `n`
    allowed in p/u, out flags in `tbl`);
    `[idx,mu,sigmaWithin,sigmaOverall] = capability(data,LSL,USL)`
    → `idx = [Cp Cpk Pp Ppk]`, subgroup rows give
    `sigmaWithin = Rbar/d2`, `[]` leaves a spec side open
  - `[fc,mae,rmse] = holt(demand,alpha,beta[,h])` → Holt
    linear-trend smoothing; `[fc,mae,rmse,seasonal] =
    holtwinters(demand,m,alpha,beta,gamma[,h])` → additive
    Holt-Winters (two full seasons minimum, exact on
    trend+seasonal series); `[fc,coef,mae,rmse,r2] =
    trendfc(demand[,h[,degree]])` → time-trend regression;
    `[idx,adjusted] = seasidx(demand,m)` → multiplicative
    seasonal indices and the deseasonalised series;
    `[r,bound] = acf(x[,maxlag])` / `pacf(x[,maxlag])` → sample
    autocorrelation / partial autocorrelation (Durbin-Levinson)
    with the 1.96/sqrt(n) white-noise band;
    `[fc,coef,sigma,aic] = arima(x,p,d,q[,h])` → ARIMA fit
    (OLS for pure AR, conditional SS with MA terms, Box-Jenkins
    MA sign) and h-step forecast, `coef = [c phi... theta...]`;
    `D = fullfact(levels)` / `D = ff2n(k)` → full-factorial
    designs (MATLAB order, first factor fastest; ff2n in
    -1/+1 coding); `[p,tbl,stats] = anovan(y,group)` → N-way
    ANOVA of a balanced full factorial, all interactions,
    highest interaction pooled as error when unreplicated;
    `D = ccdesign(k)` / `D = bbdesign(k)` → central-composite
    (rotatable alpha, face/inscribed) and Box-Behnken designs;
    `mdl = rsmfit(X,y)` + `rsmpredict(mdl,X)` → quadratic
    response surface with stationary point and its nature
    (maximum/minimum/saddle/ridge); `[path,dir,coef] =
    steepest(X,y)` → steepest-ascent path for sequential
    optimisation;
    `[s,cum,labels] = pareto(counts,labels)` and
    `[counts,edges] = histogram(x[,nbins])` / `histcounts` →
    text Pareto and histogram (Sturges/BinWidth/BinEdges);
    `mdl = mcapability(X,LSL,USL)` → multivariate capability
    (per-variable Cp/Cpk, joint normal yield, DPMO, sigma
    level) with `dpmo`/`sigmalevel` converters;
    `figure(n)`/`gcf`/`close`, `subplot(m,n,p)` (or `subplot(221)`),
    `legend('a','b')` and `sgtitle` → numbered figures with a
    subplot grid rendered side by side in ASCII and as nested
    SVG panels;
    `save`/`load`/`whos('-file',...)` → workspace `.mat` files in
    Taraz's own exact round-trip format (header `TARAZ-MAT`;
    MATLAB `.mat` files are rejected by name, not misread),
    command syntax included (`save data.mat x -append`);
    `diary`/`echo`/`format` → session log file, script-line echo,
    and display styles (`short`/`long`/`shortE`/`longE`/`shortG`/
    `longG`/`bank`/`hex`/`rat`, `compact`/`loose`);
    `dbstop in f at 3 [if cond]`/`dbstop if error`/`dbclear`/
    `dbstatus`/`dbstack`/`keyboard` → breakpoints that pause the
    REPL at a `K>>` prompt (`dbcont`/`dbstep [out]`/`dbquit`,
    locals inspectable and writable); in a script a hit is noted
    and execution continues
    `classdef T < matlab.unittest.TestCase` with `methods (Test)`
    (plus `TestClassSetup`/`TestMethodSetup`/teardown blocks),
    `testCase.verifyEqual(a,b)` / `assertEqual` / `assumeTrue`
    (AbsTol/RelTol, `verifyError(@() f(), 'id')`), and
    `r = runtests('T')` / `runtests()` / `runtests('T/testOne')`
    returning a Name/Passed/Failed/Incomplete/Duration/Details
    struct array, gated by `assertSuccess(r)`
  - `[x,fval,exitflag,output,lambda] = linprog(f,A,b[,Aeq,beq,lb,ub,options])`
    → full LP: min f'x s.t. Ax<=b, Aeq x=beq, lb<=x<=ub (`[]` omits a
    block, `lb` defaults to 0 as it always has here — pass `-inf` for free
    variables, unlike MATLAB's `-inf` default); exitflag 1/-2/-3 =
    optimal/infeasible/unbounded, `lambda` carries MATLAB-sign
    multipliers (lower/upper/ineqlin/eqlin), `linprog(problem)` struct
    form and `optimset('linprog')` supported
  - `[tbl,T,path] = cpm(durations,pred)` → critical path method. `pred`
    has one row per activity listing its predecessors (1-based, `0` =
    none, zero-padded: `[0 0;1 0;1 0;2 3]`). `tbl` columns are
    `[ES EF LS LF slack critical]`, `T` the project duration, `path`
    one critical path (the table marks every zero-slack activity when
    several critical paths exist). Cycles, self-predecessors and
    negative durations are rejected
  - `[tbl,T,path,sigma] = pert(a,m,b,pred)` → PERT with expected time
    `(a+4m+b)/6` and variance `((b-a)/6)^2` per activity; `tbl` columns
    are `[te var ES EF LS LF slack critical]` and `sigma` is the
    standard deviation of the returned critical path's duration
  - `[tbl,xlim,rlim,sigma] = xbarr(data)` → X-bar and R control-chart
    limits. `data` has one row per subgroup (at least 2) and one
    column per measurement (subgroup size 2..10, the range of the
    standard A2/D3/D4/d2 constants). `xlim`/`rlim` are `[LCL CL UCL]`
    rows (`X-double-bar +/- A2*R-bar` and `[D3*R-bar, D4*R-bar]`),
    `sigma = R-bar/d2`, and `tbl` rows are
    `[xbar R xbar_out r_out]` with the out flags 1 when that subgroup
    lies strictly outside its limits. Single output is `tbl`

Demo output (verified by running): A*B = [[19,22],[43,50]],
EOQ Q* = 707.107, M/M/1 = [0.8, 4, 3.2, 0.5, 0.4],
LP optimum x = [2;6], objective -36.

## Industrial Engineering course examples

Chapter-by-chapter worked examples, in the order of a typical IE
curriculum. Every block is executed by the test suite
(`python3 test_mr.py`), and the `assert` lines pin the
hand-computed answer, so an example cannot silently rot. Paste a
block into `./taraz` or a `.m` file and it runs as written.

### 1. Inventory control

EOQ for annual demand 10000, order cost 50, holding 2/unit/year is
`sqrt(2*10000*50/2) = 707.107`; the reorder point adds safety stock
`z*sigma*sqrt(L)`; the newsvendor critical fractile is
`cu/(cu+co) = 0.9`, so `Q = 100 + 20*norminv(0.9) = 125.63`.

```taraz
Q = eoq(10000, 50, 2);
assert(abs(Q - 707.1067811865476) < 1e-9);
[r, ss] = rop(20, 5, 4, 1.65);
assert(abs(ss - 1.65*4*sqrt(5)) < 1e-12);
assert(abs(r - (100 + ss)) < 1e-12);
[Qn, cf] = newsvendor(100, 20, 9, 1);
assert(abs(cf - 0.9) < 1e-12);
assert(abs(Qn - 125.63103131083337) < 1e-9);
disp([Q r Qn]);
```

### 2. Queueing theory

M/M/1 with lambda 8, mu 10: rho 0.8, L 4, Lq 3.2, W 0.5, Wq 0.4.
A second server drops the waiting probability (Erlang C) to
0.2286 and Wq to 0.0190.

```taraz
r = mm1(8, 10);
assert(max(abs(r - [0.8 4 3.2 0.5 0.4])) < 1e-12);
r2 = mmc(8, 10, 2);
assert(abs(r2(7) - erlangc(0.8, 2)) < 1e-12);
assert(abs(r2(5) - 0.01904761904761905) < 1e-12);
disp([r; r2(1:5)]);
```

### 3. Project scheduling (CPM/PERT)

Activities 1..4 with durations 3, 2, 4, 1 and predecessors
`-; 1; 1; 2,3`: the critical path 1-3-4 takes 8. PERT expected
times `(a+4m+b)/6` give the same network a mean and a sigma.

```taraz
[tbl, T, path] = cpm([3 2 4 1], [0 0; 1 0; 1 0; 2 3]);
assert(T == 8);
assert(all(path == [1 3 4]));
[tblp, Tp, pathp, sigma] = pert([2 1 3 1], [3 2 4 1], ...
                                [4 3 5 1], [0 0; 1 0; 1 0; 2 3]);
assert(abs(Tp - 8) < 1e-12);
assert(abs(sigma - sqrt(2)/3) < 1e-12);
disp(tbl);
```

### 4. Production planning (MRP, line balancing)

Ten units of item 1 in period 4 need 20 of item 2 (2 per unit)
and 60 of item 3 (3 per unit of item 2); with 5 of item 2 on
hand and one-period lead times the releases cascade backwards.
Takt for 450 available minutes and demand 90 is 5 minutes; the
line balances into stations of load at most the cycle time.

```taraz
[rel, rec, proj, gross] = mrp( ...
    [0 0 0 10 0 0; 0 0 0 0 0 0; 0 0 0 0 0 0], ...
    [0 2 0; 0 0 3; 0 0 0], [1 1 1], [0 5 0]);
assert(rel(1, 3) == 10);
assert(gross(2, 3) == 20);
assert(gross(3, 2) == 45);
assert(takt(450, 90) == 5);
[assign, loads, eff] = linebal([6 5 4 3 2], ...
                               [0 0; 1 0; 1 0; 2 3; 4 0], 10);
assert(max(loads) <= 10);
assert(abs(eff - 20/(10*length(loads))) < 1e-12);
disp(rel);
```

### 5. Scheduling

Johnson's rule orders the five two-machine jobs; SPT on one
machine minimises mean flow time, EDD minimises maximum lateness.

```taraz
[seq, Cmax] = johnson([3 6 5 7 4], [6 2 4 3 8]);
assert(Cmax == 27);
[seqs, tbls, mets] = jobsched([3 1 4 2], [6 4 9 5], 'spt');
assert(all(seqs == [2 4 1 3]));
[seqe, tble, mete] = jobsched([3 1 4 2], [6 4 9 5], 'edd');
assert(mete(4) <= mets(4));
disp(tbls);
```

### 6. Operations research (LP, transport, assignment, integer)

The classic LP optimum is x = [2;6], objective -36; forcing both
variables integer keeps it. The transport and assignment optima
below are the textbook ones for these tables.

```taraz
[x, fval, exitflag] = linprog([-3; -5], [1 0; 0 2; 3 2], ...
                              [4; 12; 18]);
assert(max(abs(x - [2; 6])) < 1e-9);
assert(abs(fval + 36) < 1e-9);
[xi, fvali] = intprog([-3; -5], 'all', [1 0; 0 2; 3 2], ...
                      [4; 12; 18]);
assert(all(xi == [2; 6]));
[X, total] = transport([8 6 10; 9 12 13; 14 9 16], ...
                       [20 30 25], [10 35 30]);
assert(total == 735);
[pairs, totala] = assignment([9 2 7; 6 4 3; 5 8 1]);
assert(totala == 9);
disp(X);
```

### 7. Demand forecasting

A two-period moving average of 10, 12, 14, 16 forecasts 15 next;
exponential smoothing with alpha 0.5 forecasts 14.25.

```taraz
[f, mae, rmse] = movavg([10 12 14 16], 2);
assert(f(end) == 15);
[fe, maee, rmsee] = expsmooth([10 12 14 16], 0.5);
assert(abs(fe(end) - 14.25) < 1e-12);
disp([f(end) fe(end)]);
```

### 8. Quality control

X-bar/R limits for subgroups of 3, a p-chart whose fourth
subgroup (20 defectives of 100) is out of control, and process
capability against specification limits 4 and 16.

```taraz
[tbl, xlim, rlim, sigma] = xbarr([10 11 9; 10 10 11; 9 10 10]);
assert(abs(xlim(2) - 10) < 1e-12);
[tblp, pbar] = pchart([2 3 1 20], 100);
assert(abs(pbar - 0.065) < 1e-12);
assert(tblp(4, 5) == 1);
[idx, mu] = capability([8 9 10 11 12], 4, 16);
assert(mu == 10);
assert(idx(2) > 1);
[s, c] = pareto([40 25 15 10 10], {'A', 'B', 'C', 'D', 'E'});
assert(c(2) == 65);
```

### 9. Reliability

Weibull survival at t = eta/2 with beta 2 is `exp(-0.25)`;
MTBF 10000/8 = 1250; a 2-out-of-3 system of 0.9 components is
`3*0.9^2*0.1 + 0.9^3 = 0.972`.

```taraz
[R, hazard] = wblrel(500, 1000, 2);
assert(abs(R - exp(-0.25)) < 1e-12);
[m, lambda] = mtbf(10000, 8);
assert(m == 1250);
assert(abs(sysrel([0.9 0.9 0.9], 2) - 0.972) < 1e-12);
assert(abs(sysrel([0.9 0.9], 'parallel') - 0.99) < 1e-12);
disp([R m]);
```

### 10. Decision analysis

EMV picks the gamble (EV 0.6*100 - 0.4*20 = 52) over the sure
30, and perfect information is worth 72 - 52 = 20. The AHP matrix below is
perfectly consistent, so CR is 0 and the weights are 4/7, 2/7, 1/7.

```taraz
[ev, best, evpi, eol] = emv([100, -20; 30 30], [0.6 0.4]);
assert(best == 1);
assert(abs(evpi - 20) < 1e-12);
[w, lambdaMax, CI, CR] = ahp([1 2 4; 0.5 1 2; 0.25 0.5 1]);
assert(max(abs(w - [4/7; 2/7; 1/7])) < 1e-12);
assert(abs(CR) < 1e-12);
disp(ev);
```

### 11. Simulation

Monte Carlo estimates `E[U^2] = 1/3` with a seeded stream, and
the discrete-event queue replays three customers exactly:
arrivals at 0, 1, 2 with service 2 on one server wait 0, 1, 2.

```taraz
rng(1);
[est, se, ci] = montecarlo(@(u) u.^2, 10000);
assert(abs(est - 1/3) < 4*se);
[tbl, stats] = desqueue([0 1 1], [2 2 2], 1);
assert(all(tbl(:, 5) == [0; 1; 2]));
assert(stats.meanWait == 1);
disp([est stats.meanWait]);
```

### 12. Design of experiments and response surfaces

A full factorial in two factors, its ANOVA, and a central
composite design fitted to a quadratic whose stationary point
is a maximum at (1, 0).

```taraz
D = fullfact([2 2]);
assert(all(size(D) == [4 2]));
[p, tbl] = anovan([10 12 14 16 11 13 15 17], [ff2n(2); ff2n(2)]);
assert(length(p) == 3);
X = ccdesign(2);
mdl = rsmfit(X, 10 + 2*X(:,1) - X(:,1).^2 - 2*X(:,2).^2);
assert(abs(mdl.RSquared - 1) < 1e-9);
assert(max(abs(mdl.StationaryPoint - [1 0])) < 1e-9);
disp(mdl.Nature);
```

## What does not work yet

- ND cell/struct arrays (2-D only)
- MathWorks toolboxes; graphical plotting is ASCII + SVG export
  (`saveas('fig.svg')`)

## Next steps

1. Phase 1 (core hardening done 2026-12-21: user functions, elseif,
   Persian line-numbered errors, `...` continuation, more builtins,
   full indexing; 52 tests green). Remainder: acceptance =
   10 real course scripts run unchanged. The dev loop queue lives in
   `BACKLOG-fa.md`.
2. Phase 2: IE toolbox completion (M/M/c, transportation), each tested against textbook hand-computed values.
3. Phase 3: basic `plot` done as ASCII (2026-12-21); graphical plot
   and one-click packaging remain.
4. Phase 4 (Vafa's call): Rust engine, same syntax, single binary.

Open questions for Vafa: final project name; engine language (Rust vs Julia)
for the post-prototype phase.
