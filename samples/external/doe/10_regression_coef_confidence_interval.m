x1=[5 8 3 10 6 12 4 9 7 11 2 13]';
x2=[120 200 90 260 150 310 80 230 170 290 60 340]';
y=[18.2 27.5 12.4 36.8 21.9 44.1 11.6 31.7 24.3 40.2 8.9 47.6]';
[b,bint,r,rint,st]=regress(y,[ones(12,1) x1 x2]);
for i=1:3
fprintf('%.10g\n',b(i));
fprintf('%.10g\n',bint(i,1));
fprintf('%.10g\n',bint(i,2));
end
fprintf('%.10g\n',tinv(0.975,9));
