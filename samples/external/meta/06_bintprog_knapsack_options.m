f=[-3;-2;-4;-1];
A=[2 1 3 1];
b=4;
options=optimset('Display','off');
[x,fval]=bintprog(f,A,b,[],[],[],options);
fprintf('%.10g\n', fval);
fprintf('%.10g\n', A*x);
