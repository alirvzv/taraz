c=ccdesign(2,'center',5);
fprintf('%.10g\n',size(c,1));
fprintf('%.10g\n',max(max(abs(c))));
fprintf('%.10g\n',sum(c(:,1)));
fprintf('%.10g\n',sum(c(:,2)));
fprintf('%.10g\n',sum(c(:,1).^2));
fprintf('%.10g\n',sum(c(:,2).^2));
fprintf('%.10g\n',sum(c(:,1).*c(:,2)));
nc=0;
for i=1:size(c,1)
if c(i,1)==0 && c(i,2)==0
nc=nc+1;
end
end
fprintf('%.10g\n',nc);
bb=bbdesign(3);
fprintf('%.10g\n',size(bb,1));
fprintf('%.10g\n',max(max(abs(bb))));
fprintf('%.10g\n',sum(bb(:,1)));
fprintf('%.10g\n',sum(bb(:,1).^2));
