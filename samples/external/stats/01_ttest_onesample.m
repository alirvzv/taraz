x=[10.2 9.8 10.5 10.1 9.9 10.3 10.0 10.4];
[h,p,ci,st]=ttest(x,10);
fprintf('%.10g\n',h);
fprintf('%.10g\n',p);
fprintf('%.10g\n',ci(1));
fprintf('%.10g\n',ci(2));
fprintf('%.10g\n',st.tstat);
fprintf('%.10g\n',st.df);
fprintf('%.10g\n',st.sd);
