I=[0 0.25 0.5 1;0 0.25 0.5 1;0 0.25 0.5 1;0 0.25 0.5 1];
[counts,centers]=imhist(I,4);
J=histeq(I);
fprintf('%.10g\n', counts(1));
fprintf('%.10g\n', counts(2));
fprintf('%.10g\n', counts(3));
fprintf('%.10g\n', counts(4));
fprintf('%.10g\n', mean(J(:)));
