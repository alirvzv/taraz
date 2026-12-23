a=sqrt(2);
X=[-1 -1;1 -1;-1 1;1 1;-a 0;a 0;0 -a;0 a;0 0;0 0;0 0;0 0;0 0];
y=[60.9 75.2 71.7 80 61.8147 78.2853 68.4431 79.2569 80.2 79.9 80.3 79.8 80]';
D=[ones(13,1) X(:,1) X(:,2) X(:,1).*X(:,2) X(:,1).^2 X(:,2).^2];
[b,bint,r,rint,st]=regress(y,D);
Bm=[b(5) b(4)/2;b(4)/2 b(6)];
bl=[b(2);b(3)];
xs=-0.5*inv(Bm)*bl;
for i=1:6
fprintf('%.10g\n',b(i));
end
fprintf('%.10g\n',xs(1));
fprintf('%.10g\n',xs(2));
fprintf('%.10g\n',b(1)+0.5*bl'*xs);
fprintf('%.10g\n',st(1));
