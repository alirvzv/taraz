x1=[5 8 3 10 6 12 4 9 7 11 2 13]';
x2=[120 200 90 260 150 310 80 230 170 290 60 340]';
y=[18.2 27.5 12.4 36.8 21.9 44.1 11.6 31.7 24.3 40.2 8.9 47.6]';
mdl=fitlm([x1 x2],y);
fprintf('%.10g\n',mdl.Rsquared.Ordinary);
fprintf('%.10g\n',mdl.Rsquared.Adjusted);
fprintf('%.10g\n',mdl.RMSE);
fprintf('%.10g\n',mdl.DFE);
fprintf('%.10g\n',mdl.NumObservations);
yh=predict(mdl,[8 200;5 120;12 310]);
for i=1:3
fprintf('%.10g\n',yh(i));
end
