y=[8 13 15 20;6 16 17 24;14 11 19 21;12 19 18 18;10 17 20 22];
p=anova1(y);
gm=mean(mean(y));
cm=[mean(y(:,1)) mean(y(:,2)) mean(y(:,3)) mean(y(:,4))];
ssb=5*sum((cm-gm).^2);
ssw=sum(sum((y-ones(5,1)*cm).^2));
F=(ssb/3)/(ssw/16);
fprintf('%.10g\n',p);
for i=1:4
fprintf('%.10g\n',cm(i));
end
fprintf('%.10g\n',gm);
fprintf('%.10g\n',ssb);
fprintf('%.10g\n',ssw);
fprintf('%.10g\n',F);
