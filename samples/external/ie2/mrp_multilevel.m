% Multilevel MRP explosion, lot-for-lot, 8 weeks.
% BOM: A uses 2 B and 1 C; B uses 3 D and 1 E; C uses 2 D (common part).
% Gross of a component = usage * planned order releases of its parent.
% Net = max(0, gross + safety - onhand - scheduled receipts), releases
% offset by lead time. Items processed level by level: A, B, C, D, E.
H = 8; n = 5;
gross = zeros(n, H);
gross(1,:) = [0 0 0 20 0 30 0 25];          % MPS for A
onHand = [5 10 8 40 15];
sched = zeros(n, H);
sched(2,2) = 20;                            % B scheduled receipt, week 2
sched(4,3) = 30;                            % D scheduled receipt, week 3
safety = [0 0 0 10 0];
lead = [1 2 1 1 2];
usage = zeros(n, n);                        % usage(parent, component)
usage(1,2) = 2; usage(1,3) = 1;
usage(2,4) = 3; usage(2,5) = 1;
usage(3,4) = 2;
net = zeros(n, H);
releases = zeros(n, H);
endInv = zeros(1, n);
for item = 1:n
  inv = onHand(item);
  for t = 1:H
    avail = inv + sched(item,t);
    need = gross(item,t) + safety(item);
    if need > avail
      net(item,t) = need - avail;
    else
      net(item,t) = 0;
    end
    inv = avail + net(item,t) - gross(item,t);
    if net(item,t) > 0
      releases(item,t-lead(item)) = releases(item,t-lead(item)) + net(item,t);
    end
  end
  endInv(item) = inv;
  for comp = 1:n
    if usage(item,comp) > 0
      for t = 1:H
        gross(comp,t) = gross(comp,t) + usage(item,comp)*releases(item,t);
      end
    end
  end
end
totNet = zeros(1, n); totRel = zeros(1, n); totGross = zeros(1, n);
for item = 1:n
  for t = 1:H
    totNet(item) = totNet(item) + net(item,t);
    totRel(item) = totRel(item) + releases(item,t);
    totGross(item) = totGross(item) + gross(item,t);
  end
end
fprintf('%.10g\n', totNet(1));
fprintf('%.10g\n', totRel(1));
fprintf('%.10g\n', totGross(2));
fprintf('%.10g\n', totNet(2));
fprintf('%.10g\n', totGross(3));
fprintf('%.10g\n', totNet(3));
fprintf('%.10g\n', totGross(4));
fprintf('%.10g\n', totNet(4));
fprintf('%.10g\n', totRel(4));
fprintf('%.10g\n', totGross(5));
fprintf('%.10g\n', totNet(5));
fprintf('%.10g\n', endInv(4));
fprintf('%.10g\n', endInv(5));
fprintf('%.10g\n', releases(5,1));
fprintf('%.10g\n', net(4,3));
