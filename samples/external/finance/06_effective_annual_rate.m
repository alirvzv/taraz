% Effective annual rate for nominal 12% at several compounding frequencies
earM = (1 + 0.12/12)^12 - 1;
earQ = (1 + 0.12/4)^4 - 1;
earD = (1 + 0.12/365)^365 - 1;
earC = exp(0.12) - 1;
nomSemi = 2*((1 + earM)^(1/2) - 1);
fprintf('%.10g\n', earM);
fprintf('%.10g\n', earQ);
fprintf('%.10g\n', earD);
fprintf('%.10g\n', earC);
fprintf('%.10g\n', nomSemi);
