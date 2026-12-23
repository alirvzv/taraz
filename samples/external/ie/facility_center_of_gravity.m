% Facility location by center of gravity, then weighted mean distance
x = [30 90 130 60];
y = [120 110 130 40];
q = [2000 1000 1000 2000];
sumQ = 0; sumX = 0; sumY = 0;
for i = 1:4
  sumQ = sumQ + q(i);
  sumX = sumX + x(i)*q(i);
  sumY = sumY + y(i)*q(i);
end
cx = sumX/sumQ; cy = sumY/sumQ;
weighted = 0;
for i = 1:4
  dist = sqrt((x(i)-cx)^2 + (y(i)-cy)^2);
  weighted = weighted + q(i)*dist;
end
fprintf('%.10g\n', cx);
fprintf('%.10g\n', cy);
fprintf('%.10g\n', sumQ);
fprintf('%.10g\n', weighted/sumQ);
