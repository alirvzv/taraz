% Assignment: enumerate all one-to-one matchings, keep the cheapest
cost = [12 30 21 15; 18 33 9 31; 44 25 24 21; 23 30 28 14];
best = 1e100; b1 = 0; b2 = 0; b3 = 0; b4 = 0;
for j1 = 1:4
  for j2 = 1:4
    for j3 = 1:4
      for j4 = 1:4
        if j1 ~= j2 && j1 ~= j3 && j1 ~= j4 && j2 ~= j3 && j2 ~= j4 && j3 ~= j4
          total = cost(1,j1) + cost(2,j2) + cost(3,j3) + cost(4,j4);
          if total < best
            best = total; b1 = j1; b2 = j2; b3 = j3; b4 = j4;
          end
        end
      end
    end
  end
end
fprintf('%.10g\n', best);
fprintf('%.10g\n', b1);
fprintf('%.10g\n', b2);
fprintf('%.10g\n', b3);
fprintf('%.10g\n', b4);
