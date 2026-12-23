P = pascal(4);
[L,U] = lu(P);
[Q,R] = qr(P);
C = chol(P);
fprintf('%.10g\n', norm(P - L*U));
fprintf('%.10g\n', norm(P - Q*R));
fprintf('%.10g\n', norm(P - C'*C));
d = abs(diag(R));
for k = 1:length(d)
    fprintf('%.10g\n', d(k));
end
d2 = diag(C);
for k = 1:length(d2)
    fprintf('%.10g\n', d2(k));
end
fprintf('%.10g\n', abs(prod(diag(U))));
