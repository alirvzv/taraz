% D-optimal design workflow (Montgomery DOE ch.11; MathWorks
% cordexch/rowexch/candexch/dcovary documented forms, data rewritten)
[d,X]=cordexch(4,2,'linear');
fprintf('%.10g\n',det(X'*X));
fprintf('%.10g\n',max(max(abs(X'*X-4*eye(3)))));
[d2,X2]=rowexch(4,2,'interaction');
fprintf('%.10g\n',det(X2'*X2));
C=candgen(2,'quadratic');
fprintf('%.10g\n',size(C,1));
[d3,X3,idx]=candexch(C,6,'quadratic');
fprintf('%.10g\n',det(X3'*X3));
cv=dcovary([-1 -1;-1 1;1 -1;1 1],'linear');
fprintf('%.10g\n',cv(1,1));
fprintf('%.10g\n',cv(2,2));
fprintf('%.10g\n',sum(sum(abs(cv-diag(diag(cv))))));
FX=x2fx([1 2],'quadratic');
fprintf('%.10g\n',FX(4));
fprintf('%.10g\n',FX(6));
