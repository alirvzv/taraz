% Monte Carlo simulation of M/M/1 queue (lambda=8, mu=10)
rng(42);
N = 20000;
lam = 8; mu = 10;
inter = -log(rand(N,1))/lam;
serv = -log(rand(N,1))/mu;
arrival = cumsum(inter);
depart = zeros(N,1);
wait = zeros(N,1);
for i = 1:N
    if i == 1
        start = arrival(i);
    else
        start = max(arrival(i), depart(i-1));
    end
    wait(i) = start - arrival(i);
    depart(i) = start + serv(i);
end
fprintf('%.10g\n', mean(wait));
fprintf('%.10g\n', mean(depart - arrival));
