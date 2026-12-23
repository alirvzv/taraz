t=[152 340 521 688 905 1140 1395 1710 2080 2540 3120 3900];
[parm,parmci,meanlife]=wblfit(t);
fprintf('%.10g\n',parm(1));
fprintf('%.10g\n',parm(2));
fprintf('%.10g\n',meanlife);
fprintf('%.10g\n',parmci(1,1));
fprintf('%.10g\n',parmci(2,1));
fprintf('%.10g\n',parmci(1,2));
fprintf('%.10g\n',parmci(2,2));
