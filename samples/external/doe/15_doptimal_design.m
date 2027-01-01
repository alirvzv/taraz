% D-optimal design workflow (Montgomery DOE ch.11; MathWorks
% cordexch/rowexch/candexch/dcovary documented forms, data rewritten)
[d,X]=cordexch(2,4,'linear');
fprintf('%.10g\n',det(X'*X));
fprintf('%.10g\n',max(max(abs(X'*X-4*eye(3)))));
[d2,X2]=rowexch(2,4,'interaction');
fprintf('%.10g\n',det(X2'*X2));
[C,FXC]=candgen(2,'quadratic');
fprintf('%.10g\n',size(C,1));
idx=candexch(FXC,6); X3=FXC(idx,:);
fprintf('%.10g\n',det(X3'*X3));
t=linspace(-1,1,8)';
[d4,X4]=dcovary(3,t,'linear');
fprintf('%.10g\n',size(d4,1));
fprintf('%.10g\n',size(d4,2));
fprintf('%.10g\n',max(abs(d4(:,4)-t)));
FX=x2fx([1 2],'quadratic');
fprintf('%.10g\n',FX(4));
fprintf('%.10g\n',FX(6));
