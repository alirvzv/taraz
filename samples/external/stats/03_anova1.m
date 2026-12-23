y=[5 7 6;6 8 7;5 9 8;7 8 6;6 7 7];
[p,tbl]=anova1(y);
fprintf('%.10g\n',p);
fprintf('%.10g\n',mean(y(:,1)));
fprintf('%.10g\n',mean(y(:,2)));
fprintf('%.10g\n',mean(y(:,3)));
