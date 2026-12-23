u = [1 2 3];
v = [4 5 6];
w = conv(u, v);
for k = 1:length(w)
    fprintf('%.10g\n', w(k));
end
h = [1 1 1 1]/4;
y = conv(h, [2 4 6 8 10]);
for k = 1:length(y)
    fprintf('%.10g\n', y(k));
end
