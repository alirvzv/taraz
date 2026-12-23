sys = tf(25, [1 6 25]);
s = stepinfo(sys);
fprintf('%.10g\n', s.RiseTime);
fprintf('%.10g\n', s.SettlingTime);
fprintf('%.10g\n', s.Overshoot);
fprintf('%.10g\n', s.Peak);
fprintf('%.10g\n', s.PeakTime);
fprintf('%.10g\n', s.SteadyState);
