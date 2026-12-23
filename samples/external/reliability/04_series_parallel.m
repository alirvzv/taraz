R=[0.95 0.98 0.9 0.99];
fprintf('%.10g\n',sysrel(R,'series'));
fprintf('%.10g\n',sysrel(R,'parallel'));
fprintf('%.10g\n',prod(R));
