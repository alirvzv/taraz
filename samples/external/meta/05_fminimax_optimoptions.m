fun=@(x) [(x(1)-1)^2+1; (x(1)+1)^2+1];
options=optimoptions('fminimax','Display','off');
[x,fval,maxfval]=fminimax(fun,0.5,[],[],[],[],[],[],[],options);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', maxfval);
