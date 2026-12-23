c4=0.94; sA=3/c4; sB=1/c4;
CpA=(110-90)/(6*sA); CpkA=min(110-100,100-90)/(3*sA);
CpB=(110-90)/(6*sB); CpkB=min(110-105,105-90)/(3*sB);
fprintf('%.10g\n',CpA);
fprintf('%.10g\n',CpkA);
fprintf('%.10g\n',CpB);
fprintf('%.10g\n',CpkB);
