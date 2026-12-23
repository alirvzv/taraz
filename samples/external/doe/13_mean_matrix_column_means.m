y=[8 13 15 20;6 16 17 24;14 11 19 21];
cm=mean(y);
fprintf('%.10g\n',size(cm,1));
fprintf('%.10g\n',size(cm,2));
for i=1:4
fprintf('%.10g\n',cm(i));
end
