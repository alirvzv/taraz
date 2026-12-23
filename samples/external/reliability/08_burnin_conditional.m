[R0,h0,p0]=wblrel(100,2000,0.7);
[R1,h1,p1]=wblrel(1100,2000,0.7);
fprintf('%.10g\n',R0);
fprintf('%.10g\n',R1/R0);
fprintf('%.10g\n',wblrel(1000,2000,0.7));
