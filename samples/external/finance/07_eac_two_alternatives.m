% Equivalent annual cost of two unequal-life alternatives at 10%
i = 0.10;
crA = 50000*(i*(1+i)^5/((1+i)^5 - 1)) - 5000*(i/((1+i)^5 - 1));
eacA = crA + 10000;
crB = 80000*(i*(1+i)^8/((1+i)^8 - 1)) - 10000*(i/((1+i)^8 - 1));
eacB = crB + 6000;
choice = 2;
if eacA < eacB
  choice = 1;
end
fprintf('%.10g\n', eacA);
fprintf('%.10g\n', eacB);
fprintf('%.10g\n', eacA - eacB);
fprintf('%.10g\n', choice);
fprintf('%.10g\n', crA);
fprintf('%.10g\n', crB);
