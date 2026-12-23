% Additive Holt-Winters forecasting, season length 4, 12 observations.
% Initial level = mean of first season, trend = (mean season 2 -
% mean season 1)/4, seasonal indices = first-season deviations.
% One-step-ahead errors accumulated over periods 5..12, then 4 forecasts.
y = [112 118 130 124 120 126 140 132 128 136 150 142];
m = 4; n = 12;
alpha = 0.3; beta = 0.1; gamma = 0.2;
level = 0; mean2 = 0;
for i = 1:m
  level = level + y(i)/m;
  mean2 = mean2 + y(i+m)/m;
end
trend = (mean2 - level)/m;
seas = zeros(1, m);
for i = 1:m
  seas(i) = y(i) - level;
end
sse = 0; sape = 0; cnt = 0;
for t = m+1:n
  sIdx = mod(t-1, m) + 1;
  f = level + trend + seas(sIdx);
  err = y(t) - f;
  sse = sse + err*err;
  aerr = err;
  if aerr < 0
    aerr = -aerr;
  end
  sape = sape + aerr/y(t);
  cnt = cnt + 1;
  newLevel = alpha*(y(t) - seas(sIdx)) + (1-alpha)*(level + trend);
  newTrend = beta*(newLevel - level) + (1-beta)*trend;
  seas(sIdx) = gamma*(y(t) - newLevel) + (1-gamma)*seas(sIdx);
  level = newLevel;
  trend = newTrend;
end
fprintf('%.10g\n', level);
fprintf('%.10g\n', trend);
for i = 1:m
  fprintf('%.10g\n', seas(i));
end
for k = 1:m
  sIdx = mod(n+k-1, m) + 1;
  fprintf('%.10g\n', level + k*trend + seas(sIdx));
end
fprintf('%.10g\n', sse);
fprintf('%.10g\n', sape/cnt*100);
