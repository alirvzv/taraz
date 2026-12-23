x=[1 1 2 2 2 3 3 3 3 4 4 5 5 6 2 3 4 3 2 4]';
[h,p,st]=chi2gof(x,'Edges',[0 1.5 2.5 3.5 4.5 7],'Expected',[3 4 5 5 3]);
fprintf('%.10g\n',h);
fprintf('%.10g\n',p);
fprintf('%.10g\n',st.chi2stat);
fprintf('%.10g\n',st.df);
