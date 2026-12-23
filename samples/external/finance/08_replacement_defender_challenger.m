% Defender (market value now) vs challenger, annual worth at 10%
i = 0.10;
crD = 25000*(i*(1+i)^4/((1+i)^4 - 1)) - 5000*(i/((1+i)^4 - 1));
awD = crD + 20000;
crC = 100000*(i*(1+i)^10/((1+i)^10 - 1)) - 10000*(i/((1+i)^10 - 1));
awC = crC + 12000;
decision = 2;
if awD < awC
  decision = 1;
end
mc = (25000 - 21000) + i*25000 + 19500;
fprintf('%.10g\n', awD);
fprintf('%.10g\n', awC);
fprintf('%.10g\n', awD - awC);
fprintf('%.10g\n', decision);
fprintf('%.10g\n', mc);
fprintf('%.10g\n', mc - awC);
