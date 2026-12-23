X=[1 2 3 4 5 6]'; Y=[2.1 3.9 6.2 7.8 10.1 11.9]';
[b,bint,r,rint,st]=regress(Y,[ones(6,1) X]);
fprintf('%.10g\n',b(1));
fprintf('%.10g\n',b(2));
fprintf('%.10g\n',st(1));
fprintf('%.10g\n',st(2));
fprintf('%.10g\n',st(3));
fprintf('%.10g\n',sum(r.^2));
