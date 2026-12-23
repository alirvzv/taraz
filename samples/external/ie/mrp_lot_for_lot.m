% MRP gross-to-net, lot-for-lot, one-week lead time (releases = net shifted)
gross = [35 30 40 0 10 40 30 0 30 55];
onHand = 35; setupCost = 100; holdCost = 1;
setups = 0; sumNet = 0; holdingUnits = 0;
for t = 1:length(gross)
  if onHand >= gross(t)
    onHand = onHand - gross(t);
    net = 0;
  else
    net = gross(t) - onHand;
    onHand = 0;
    setups = setups + 1;
  end
  sumNet = sumNet + net;
  holdingUnits = holdingUnits + onHand;
end
ordering = setups*setupCost;
holding = holdingUnits*holdCost;
fprintf('%.10g\n', setups);
fprintf('%.10g\n', ordering);
fprintf('%.10g\n', holding);
fprintf('%.10g\n', ordering + holding);
fprintf('%.10g\n', sumNet);
fprintf('%.10g\n', onHand);
