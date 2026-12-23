% M/M/c Erlang C for c = 3,4,5 (lambda=10/h, mu=4/h per server)
lambda = 10; mu = 4; a = lambda/mu;
cs = [3 4 5];
fprintf('%.10g\n', a/cs(1));
for idx = 1:3
  c = cs(idx); rho = a/c;
  term = 1; s = 1;
  for k = 1:c-1
    term = term*a/k;
    s = s + term;
  end
  termC = term*a/c;
  last = termC/(1 - rho);
  C = last/(s + last);
  WqMin = 60*C/(c*mu - lambda);
  fprintf('%.10g\n', C);
  fprintf('%.10g\n', WqMin);
end
