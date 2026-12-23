% vars LA/Detroit/NewOrleans x Denver/Miami; supplies 1000/1500/1200, demands 2300/1400
f=[80;215;100;108;102;68];
Aeq=[1 1 0 0 0 0; 0 0 1 1 0 0; 0 0 0 0 1 1; 1 0 1 0 1 0; 0 1 0 1 0 1];
beq=[1000;1500;1200;2300;1400];
lb=zeros(6,1);
[x,fval]=linprog(f,[],[],Aeq,beq,lb);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', x(3));
fprintf('%.10g\n', x(4));
fprintf('%.10g\n', x(5));
fprintf('%.10g\n', x(6));
fprintf('%.10g\n', fval);
