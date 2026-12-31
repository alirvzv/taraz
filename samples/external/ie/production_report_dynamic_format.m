% Production-shift report: the column width and the number of
% decimals are chosen at runtime (widest label, reporting
% precision), so the report lines use the documented sprintf
% asterisk operators: %*d, %.*f and %*.*f take the field width
% and precision from the argument list, as pairs/triplets when
% the format recycles over an array. Each line is reported by
% its length and character-code sum so spacing is checked too.
util = [0.8734 0.9125 0.6649];   % shift utilization
width = 8;
decimals = 2;
line = sprintf('%*.*f', width, decimals, util(1));
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
line = sprintf('%.*f|', decimals, util(2));
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% good-unit counts, one width/value pair per shift
line = sprintf('%*d', [3 42 6 1234]);
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% yield percent at two reporting precisions, recycled pairs
line = sprintf('%.*f|', [1 98.76 3 98.76]);
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% station label padded to the report column
line = sprintf('%*s|', 10, 'Press');
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% negative dynamic width left-justifies the count
line = sprintf('%*d|', -6, 42);
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% whole-percent utilization: empty precision means zero decimals
line = sprintf('%.f', util(3) * 100);
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% width/precision/value triplets recycled over two shifts
line = sprintf('%*.*f|', [8 2 util(1) 6 1 util(2)]);
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% defect-code column truncated to the chosen precision
line = sprintf('%.*s', 4, 'defect');
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
% zero-padded batch number at a runtime width
line = sprintf('%0*d', 5, 42);
fprintf('%.10g\n', length(line));
fprintf('%.10g\n', sum(double(line)));
