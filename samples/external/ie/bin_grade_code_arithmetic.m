% Warehouse bin codes and ABC grade letters: char arithmetic reads
% letters by code point, so offsets, gaps and scores come straight
% from subtraction (documented MATLAB char semantics).
bins = 'ABCDE';
offsets = bins - 'A';
fprintf('%.10g\n', offsets);
nextCodes = bins(1:4) + 1;
fprintf('%.10g\n', nextCodes);
fprintf('%.10g\n', double(char(bins + 2)));
grades = 'AABCC';
score = 'D' - grades;
fprintf('%.10g\n', score);
fprintf('%.10g\n', sum(score));
lower = 'abcde';
fprintf('%.10g\n', lower - bins);
fprintf('%.10g\n', mean(lower - bins));
fprintf('%.10g\n', double(grades == 'A'));
fprintf('%.10g\n', sum(grades == 'A'));
fprintf('%.10g\n', double(grades <= 'B'));
weights = [10 20 30 40 50];
weighted = (grades - 'A' + 1) .* weights;
fprintf('%.10g\n', weighted);
fprintf('%.10g\n', sum(weighted));
labels = ['AB'; 'CD'];
codes = double(labels);
fprintf('%.10g\n', codes(:));
shifted = labels + 1;
fprintf('%.10g\n', shifted(:));
msg = "bin-" + 3;
fprintf('%.10g\n', strlength(msg));
fprintf('%.10g\n', double(msg == "bin-3"));
