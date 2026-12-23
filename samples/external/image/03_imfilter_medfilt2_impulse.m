I=zeros(5);
I(3,3)=1;
h=fspecial('average',[3 3]);
J=imfilter(I,h,'replicate');
M=medfilt2(I,[3 3]);
fprintf('%.10g\n', J(3,3));
fprintf('%.10g\n', J(2,4));
fprintf('%.10g\n', M(3,3));
fprintf('%.10g\n', sum(M(:)));
