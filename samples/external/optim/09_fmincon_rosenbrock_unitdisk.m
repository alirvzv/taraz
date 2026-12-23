fun=@(x) 100*(x(2)-x(1)^2)^2+(1-x(1))^2;
x0=[0,0];
[x,fval]=fmincon(fun,x0,[],[],[],[],[],[],@unitdisk);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);

function [c,ceq]=unitdisk(x)
c=x(1)^2+x(2)^2-1;
ceq=[];
end
