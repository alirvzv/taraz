I=[zeros(8,4) ones(8,4)];
BW=edge(I,'sobel',0.1);
fprintf('%.10g\n', sum(BW(:)));
fprintf('%.10g\n', double(BW(4,4)));
fprintf('%.10g\n', double(BW(4,5)));
fprintf('%.10g\n', double(BW(4,1)));
