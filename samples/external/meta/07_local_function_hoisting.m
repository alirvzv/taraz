s = sq(3);
r = sqrt(4);
fprintf('%.10g\n', s);
fprintf('%.10g\n', r);
function y = sq(x)
    y = x * x;
end
function y = sqrt(x)
    y = x + 100;
end
