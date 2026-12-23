d=ff2n(3);
y=[52 68 49 63 71 66 84 79]';
A=d(:,1); B=d(:,2); C=d(:,3);
X=[A B C A.*B A.*C B.*C A.*B.*C];
eff=(X'*y)/4;
ss=((X'*y).^2)/8;
fprintf('%.10g\n',mean(y));
for i=1:7
fprintf('%.10g\n',eff(i));
end
fprintf('%.10g\n',ss(1));
fprintf('%.10g\n',sum(ss));
fprintf('%.10g\n',sum((y-mean(y)).^2));
