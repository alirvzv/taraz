I=[0.2*ones(4,8);0.8*ones(4,8)];
level=graythresh(I);
BW=imbinarize(I);
fprintf('%.10g\n', sum(BW(:))/64);
fprintf('%.10g\n', double(level>0.2 && level<0.8));
