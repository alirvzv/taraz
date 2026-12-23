x=[-0.5 0.1 0.3 -1.2 0.8 0.0 1.5 -0.2]';
[h,p,k]=kstest(x);
fprintf('%.10g\n',h);
fprintf('%.10g\n',p);
fprintf('%.10g\n',k);
