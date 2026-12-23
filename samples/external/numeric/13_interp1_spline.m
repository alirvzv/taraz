x = [-0.4 0 0.4 0.8 1.2];
f = [-0.204 -0.07 -0.006 0.442 1.658];
fprintf('%.10g\n', interp1(x, f, -0.3));
fprintf('%.10g\n', interp1(x, f, -0.3, 'spline'));
fprintf('%.10g\n', spline(x, f, -0.3));
