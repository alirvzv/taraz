% CPM: forward/backward pass, critical path
% activities A..G, durations, predecessors (0 = none, else list padded)
dur = [3 2 4 2 5 3 2];
pred = [0 0 0;
        1 0 0;
        1 0 0;
        2 3 0;
        3 0 0;
        4 5 0;
        6 0 0];
n = length(dur);
ES = zeros(1, n); EF = zeros(1, n);
for i = 1:n
    es = 0;
    for j = 1:3
        p = pred(i, j);
        if p > 0
            es = max(es, EF(p));
        end
    end
    ES(i) = es;
    EF(i) = es + dur(i);
end
T = max(EF);
LF = T*ones(1, n); LS = zeros(1, n);
for i = n:-1:1
    lf = T;
    for k = 1:n
        for j = 1:3
            if pred(k, j) == i
                lf = min(lf, LS(k));
            end
        end
    end
    LF(i) = lf;
    LS(i) = lf - dur(i);
end
slack = LS - ES;
fprintf('%.10g\n', T);
for i = 1:n
    fprintf('%.10g\n', slack(i));
end
