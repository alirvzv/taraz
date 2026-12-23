sys = tf(2, [1 3 2 0]);
[Gm, Pm, Wcg, Wcp] = margin(sys);
fprintf('%.10g\n', Gm);
fprintf('%.10g\n', Pm);
fprintf('%.10g\n', Wcg);
fprintf('%.10g\n', Wcp);
