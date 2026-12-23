y=[10 14 18;12 15 17;13 18 22;15 17 24;11 20 26;13 22 25];
p=anova2(y,2);
for i=1:3
fprintf('%.10g\n',p(i));
end
fprintf('%.10g\n',mean(mean(y)));
fprintf('%.10g\n',mean(mean(y(1:2,:))));
fprintf('%.10g\n',mean(mean(y(3:4,:))));
fprintf('%.10g\n',mean(mean(y(5:6,:))));
fprintf('%.10g\n',mean(y(:,1)));
fprintf('%.10g\n',mean(y(:,2)));
fprintf('%.10g\n',mean(y(:,3)));
