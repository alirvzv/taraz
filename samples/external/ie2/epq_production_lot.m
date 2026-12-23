% Economic production quantity (finite production rate EPQ):
% Q* = sqrt(2 D S / (h (1 - D/p))); inventory builds at rate p - D.
D = 12000;        % demand, units/year
S = 150;          % setup cost per production run
h = 2;            % holding cost, per unit per year
p = 30000;        % production rate, units/year
c = 4.5;          % unit production cost
Q = sqrt(2*D*S/(h*(1 - D/p)));
maxInv = Q*(1 - D/p);
avgInv = maxInv/2;
cycleTime = Q/D;
runTime = Q/p;
runsPerYear = D/Q;
annualRelevant = S*D/Q + h*avgInv;
annualTotal = annualRelevant + c*D;
fprintf('%.10g\n', Q);
fprintf('%.10g\n', maxInv);
fprintf('%.10g\n', avgInv);
fprintf('%.10g\n', cycleTime);
fprintf('%.10g\n', runTime);
fprintf('%.10g\n', runsPerYear);
fprintf('%.10g\n', annualRelevant);
fprintf('%.10g\n', annualTotal);
