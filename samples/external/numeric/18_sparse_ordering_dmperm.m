n = 40;
A = sparse(n, n);
A(1, :) = 1;
A(:, 1) = 1;
A = A + 40*speye(n);
p = amd(A);
fprintf('%.10g\n', nnz(chol(A(p, p))));
B = sparse([1 1 0 0 0 0 0; 0 1 1 0 0 0 0; 0 0 0 1 1 0 0; ...
            0 0 0 0 1 0 0; 0 0 0 0 0 1 0; 0 0 0 0 0 1 1; ...
            0 0 0 0 0 0 1]);
fprintf('%.10g\n', sprank(B));
[p2, q2, r2, s2, cc2, rr2] = dmperm(B);
fprintf('%.10g\n', rr2(4) - 1);
C = sparse(4, 4);
C(1, :) = 1;
C(:, 1) = 1;
C = C + speye(4);
fprintf('%.10g\n', sum(etree(C)));
fprintf('%.10g\n', sum(colperm(sparse([1 0 1 0; 1 1 0 0; 0 1 0 0])) .* [1 2 3 4]));
D = spconvert([1 2 3; 2 1 4; 3 3 0]);
fprintf('%.10g\n', nnz(D));
fprintf('%.10g\n', sum(sum(spones(D))));
fprintf('%.10g\n', sum(sum(spfun(@(x) x.^2, D))));
