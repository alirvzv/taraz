options=optimoptions('patternsearch','Display','off','MeshTolerance',1e-6);
[x,fval]=patternsearch(@(x) (x(1)-1)^2+(x(2)-2)^2,[0 0],[],[],[],[],[],[],options);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
