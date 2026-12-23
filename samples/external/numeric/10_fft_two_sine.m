t = 0:1/100:1-1/100;
x = sin(2*pi*15*t) + sin(2*pi*40*t);
y = fft(x);
fprintf('%.10g\n', abs(y(16)));
fprintf('%.10g\n', abs(y(41)));
fprintf('%.10g\n', max(abs(y)));
fprintf('%.10g\n', sum(abs(y)));
