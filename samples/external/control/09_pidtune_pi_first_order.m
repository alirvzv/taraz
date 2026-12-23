sys = tf(2, [10 1]);
c = pidtune(sys, 'pi', 0.5);
fprintf('%.10g\n', c.Kp);
fprintf('%.10g\n', c.Ki);
