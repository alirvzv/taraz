RGB=cat(3,[1 0;0 1],[0 1;0 1],[0 0;1 1]);
I=rgb2gray(RGB);
fprintf('%.10g\n', I(1,1));
fprintf('%.10g\n', I(1,2));
fprintf('%.10g\n', I(2,1));
fprintf('%.10g\n', I(2,2));
