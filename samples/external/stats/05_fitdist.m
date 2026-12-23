x=[10.2 9.8 10.5 10.1 9.9 10.3 10.0 10.4]';
pd=fitdist(x,'Normal');
e=[1.2 0.4 2.1 0.8 1.5 0.3 2.8 1.0 0.6 1.9]';
pe=fitdist(e,'Exponential');
fprintf('%.10g\n',pd.ParameterValues(1));
fprintf('%.10g\n',pd.ParameterValues(2));
fprintf('%.10g\n',pd.Mean);
fprintf('%.10g\n',pe.ParameterValues(1));
fprintf('%.10g\n',pe.Mean);
