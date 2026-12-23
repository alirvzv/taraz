options=optimset('TolX',1e-12,'Display','off');
a=fzero(@sin,3,options);
b=fzero(@cos,[1,2],options);
c=fzero(@(x) x^3-2*x-5,2,options);
fprintf('%.10g\n', a);
fprintf('%.10g\n', b);
fprintf('%.10g\n', c);
