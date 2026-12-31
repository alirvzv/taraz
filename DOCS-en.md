# Taraz documentation (English)

This file translates `DOCS-fa.md` section by section. So far section 2
(the basic language) is translated; the full function index and the
remaining sections are still in `DOCS-fa.md`. Every code block below is
runnable as-is, exactly as in the Persian original (only the comments
are translated).

## 2. The basic language: matrices, indexing, loops, functions

```taraz
A = [1 2; 3 4];
B = A * A;          % matrix multiplication
C = A .* A;         % element-wise
x = A(2, 1);        % 1-based index: row 2, column 1
row = A(1, :);      % every column of row 1
mask = A > 2;       % logical mask
big = A(mask);
s = 0;
for i = 1:10
    s = s + i;
end
disp(s)             % 55
```

```taraz
function y = sq(x)
    y = x * x;
end
f = @(x) x + 1;     % anonymous function
disp(sq(3) + f(1))  % 11
C = {1, 'a'; [1 2], @sqrt};
st.name = 'taraz';
st.phase = 50;
disp(st.name)
m = containers.Map({'a', 'b'}, {1, 2});  % key/value map
m('c') = 3;
disp(m('c') + m.Count)                   % 6
function y = counter()
    persistent c          % survives between calls, starts as []
    if isempty(c), c = 0; end
    c = c + 1;
    y = c;
end
disp(counter() + counter())  % 1 + 2
global g
g = 10;                   % a global store shared with functions
function y = scale(x, opts)
    arguments
        x (1,1) double {mustBePositive}
        opts.Factor (1,1) double = 2
    end
    y = x * opts.Factor;
end
disp(scale(3, 'Factor', 10))  % 30
```
