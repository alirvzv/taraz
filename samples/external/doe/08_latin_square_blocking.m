y=[23 19 18 25;16 25 29 26;19 37 25 28;27 30 25 22];
gm=mean(mean(y));
rm=mean(y,2);
cm=mean(y,1);
tm=[mean([y(1,1) y(2,4) y(3,3) y(4,2)]) mean([y(1,2) y(2,1) y(3,4) y(4,3)]) mean([y(1,3) y(2,2) y(3,1) y(4,4)]) mean([y(1,4) y(2,3) y(3,2) y(4,1)])];
ss_row=4*sum((rm-gm).^2);
ss_col=4*sum((cm-gm).^2);
ss_trt=4*sum((tm-gm).^2);
ss_tot=sum(sum((y-gm).^2));
ss_err=ss_tot-ss_row-ss_col-ss_trt;
F=(ss_trt/3)/(ss_err/6);
fprintf('%.10g\n',gm);
for i=1:4
fprintf('%.10g\n',tm(i));
end
fprintf('%.10g\n',ss_row);
fprintf('%.10g\n',ss_col);
fprintf('%.10g\n',ss_trt);
fprintf('%.10g\n',ss_err);
fprintf('%.10g\n',F);
fprintf('%.10g\n',1-fcdf(F,3,6));
