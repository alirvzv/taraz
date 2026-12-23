[R,h,pdf]=wblrel(500,1200,2.5);
fprintf('%.10g\n',R);
fprintf('%.10g\n',h);
fprintf('%.10g\n',pdf);
fprintf('%.10g\n',1-wblcdf(500,1200,2.5));
