% Laney p' and u' charts (step 885): attribute
% charts when the subgroup rate itself varies
% between subgroups (overdispersion), and the
% mirror case of underdispersion.
%
% The course set had X-bar/R and Cp/Cpk (spc.m),
% CUSUM/EWMA, Western Electric and Nelson run
% rules, economic chart design and non-normal
% capability, but no attribute chart at all --
% and the plain p/u chart is exactly the chart
% that breaks first in practice: with large
% subgroups its limits shrink like 1/sqrt(n)
% while the between-subgroup component of
% variation does not shrink at all, so a stable
% process signals constantly.  Laney's fix
% (D. B. Laney, "Improved Control Charts for
% Attributes", Quality Engineering 14(4), 2002;
% Montgomery, Introduction to Statistical
% Quality Control, ch. 7) standardises each
% subgroup, z_i = (p_i - pbar)/sqrt(pbar(1-pbar)
% /n_i), estimates the extra dispersion sigma_z
% from the moving range of the z_i (MRbar/1.128),
% and widens (or, under underdispersion,
% narrows) the limits by sigma_z.
%
% Parts: (A) a 40-subgroup p chart, n_i from
% 600 to 1200, synthetic and labelled: subgroup
% rates drawn N(0.02, 0.01^2) then binomial
% counts (numpy seed 2, chosen so the failure
% mode is visible; the witness regenerates the
% embedded counts from the seed and model).
% (B) a 36-subgroup u chart, inspection areas
% 4..9, rates N(2.4, 1.1^2) then Poisson counts
% (seed 1002).  (C) underdispersion: 30 subgroups
% of 400 constructed deterministically with
% z-scale 0.35, the last 6 shifted from p=0.05
% to 0.075 -- the plain chart is blind, p'
% is not.  (D) exact false-alarm and power
% sweep under the beta-binomial (intraclass
% rho): p0 in {0.01, 0.05}, n in {100, 500,
% 2000}, rho in {0, 0.001, 0.005, 0.02}, plain
% vs Laney limits at the true sigma_z =
% sqrt(1+(n-1)rho), power at p = 2*p0; pmf by
% the beta-binomial recurrence.  (E) exact cost
% choice of the limit multiplier L for the
% Laney chart at p0=0.02, n=1000, rho=0.005,
% shift to 0.03, synthetic prices stated in the
% code.  (F) Phase-I estimation uncertainty:
% exact chi-square interval for the sigma_z
% estimate factor and the false-alarm range it
% induces, by number of subgroups m.
%
% Output is numbers only, in the order the
% witness consumes them.  LCLs are clipped at 0
% for printing; flags are decided by z.

V = zeros(1, 3000);
k = 0;

% ---------- (A) p chart, overdispersed ----------
na = [900 1200 800 1100 700 1000 600 900 1200 800 ...
      1100 700 1000 600 900 1200 800 1100 700 1000 ...
      600 900 1200 800 1100 700 1000 600 900 1200 ...
      800 1100 700 1000 600 900 1200 800 1100 700];
xa = [25 19 16 1 29 34 8 19 19 13 39 9 13 5 23 17 ...
      12 19 10 11 17 21 28 26 13 20 38 4 4 1 20 13 ...
      26 21 8 30 21 21 5 10];
ma = 40;
sx = 0; sn = 0;
for i = 1:ma, sx = sx + xa(i); sn = sn + na(i); end
pbara = sx / sn;
za = zeros(1, ma);
for i = 1:ma
    za(i) = (xa(i)/na(i) - pbara) / ...
        sqrt(pbara*(1-pbara)/na(i));
end
mra = 0;
for i = 2:ma, mra = mra + abs(za(i) - za(i-1)); end
mrbara = mra / (ma - 1);
sza = mrbara / 1.128;
nsa = 0; nla = 0; firsta = 0;
for i = 1:ma
    if abs(za(i)) > 3
        nsa = nsa + 1;
        if firsta == 0, firsta = i; end
    end
    if abs(za(i)) > 3*sza, nla = nla + 1; end
end
nbar = sn / ma;
theorya = sqrt(1 + nbar*0.01^2/(0.02*0.98));
hdr = [ma pbara sza std(za) mrbara nsa nla firsta theorya];
for i = 1:9, k = k + 1; V(k) = hdr(i); end
for i = 1:ma
    se = sqrt(pbara*(1-pbara)/na(i));
    ucls = pbara + 3*se; lcls = pbara - 3*se;
    if lcls < 0, lcls = 0; end
    ucll = pbara + 3*sza*se; lcll = pbara - 3*sza*se;
    if lcll < 0, lcll = 0; end
    fs = 0; if abs(za(i)) > 3, fs = 1; end
    fl = 0; if abs(za(i)) > 3*sza, fl = 1; end
    row = [i na(i) xa(i) xa(i)/na(i) za(i) ucls lcls ...
           ucll lcll fs fl];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (B) u chart, overdispersed ----------
ab = [9 8 7 6 5 4 9 8 7 6 5 4 9 8 7 6 5 4 ...
      9 8 7 6 5 4 9 8 7 6 5 4 9 8 7 6 5 4];
cb = [21 6 30 16 3 10 28 5 30 8 13 14 12 8 9 12 ...
      11 5 26 13 20 10 1 8 9 3 19 0 10 17 41 17 9 ...
      9 4 14];
mb = 36;
sc = 0; sa = 0;
for i = 1:mb, sc = sc + cb(i); sa = sa + ab(i); end
ubarb = sc / sa;
zb = zeros(1, mb);
for i = 1:mb
    zb(i) = (cb(i)/ab(i) - ubarb) / sqrt(ubarb/ab(i));
end
mrb = 0;
for i = 2:mb, mrb = mrb + abs(zb(i) - zb(i-1)); end
mrbarb = mrb / (mb - 1);
szb = mrbarb / 1.128;
nsb = 0; nlb = 0; firstb = 0;
for i = 1:mb
    if abs(zb(i)) > 3
        nsb = nsb + 1;
        if firstb == 0, firstb = i; end
    end
    if abs(zb(i)) > 3*szb, nlb = nlb + 1; end
end
hdr = [mb ubarb szb std(zb) mrbarb nsb nlb firstb];
for i = 1:8, k = k + 1; V(k) = hdr(i); end
for i = 1:mb
    se = sqrt(ubarb/ab(i));
    ucls = ubarb + 3*se; lcls = ubarb - 3*se;
    if lcls < 0, lcls = 0; end
    ucll = ubarb + 3*szb*se; lcll = ubarb - 3*szb*se;
    if lcll < 0, lcll = 0; end
    fs = 0; if abs(zb(i)) > 3, fs = 1; end
    fl = 0; if abs(zb(i)) > 3*szb, fl = 1; end
    row = [i ab(i) cb(i) cb(i)/ab(i) zb(i) ucls lcls ...
           ucll lcll fs fl];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) underdispersion + shift ----------
mc = 30; nc = 400; p0c = 0.05;
sec = sqrt(p0c*(1-p0c)/nc);
xc = zeros(1, mc);
for i = 1:mc
    w = norminv((mod(i*7, 30) + 1 - 0.5)/30);
    pc = p0c + 0.35*sec*w;
    if i > 24, pc = 0.075 + 0.35*sec*w; end
    xc(i) = round(nc*pc);
end
sxc = 0;
for i = 1:mc, sxc = sxc + xc(i); end
pbarc = sxc/(mc*nc);
zc = zeros(1, mc);
for i = 1:mc
    zc(i) = (xc(i)/nc - pbarc) / ...
        sqrt(pbarc*(1-pbarc)/nc);
end
mrc = 0;
for i = 2:mc, mrc = mrc + abs(zc(i) - zc(i-1)); end
szc = (mrc/(mc-1))/1.128;
nsc = 0; nlc = 0; nsc6 = 0; nlc6 = 0;
for i = 1:mc
    if abs(zc(i)) > 3
        nsc = nsc + 1;
        if i > 24, nsc6 = nsc6 + 1; end
    end
    if abs(zc(i)) > 3*szc
        nlc = nlc + 1;
        if i > 24, nlc6 = nlc6 + 1; end
    end
end
hdr = [mc nc pbarc szc std(zc) nsc nlc nsc6 nlc6];
for i = 1:9, k = k + 1; V(k) = hdr(i); end
for i = 1:mc
    fs = 0; if abs(zc(i)) > 3, fs = 1; end
    fl = 0; if abs(zc(i)) > 3*szc, fl = 1; end
    row = [i xc(i) xc(i)/nc zc(i) fs fl];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (D) exact beta-binomial sweep ----------
alpha0 = 2*(1 - normcdf(3));
p0s = [0.01 0.05];
ns = [100 500 2000];
rhos = [0 0.001 0.005 0.02];
for a1 = 1:2
  for a2 = 1:3
    for a3 = 1:4
        p0 = p0s(a1); n = ns(a2); rho = rhos(a3);
        sz = sqrt(1 + (n-1)*rho);
        se = sqrt(p0*(1-p0)/n);
        % pmf at p0 and at 2*p0 by recurrence;
        % tails beyond plain (3se) and Laney
        % (3*sz*se) limits summed exactly.
        al = zeros(1, 4);   % std, laney, pow std, pow laney
        for rep = 1:2
            p = p0;
            if rep == 2, p = 2*p0; end
            if rho == 0
                pmf = (1-p)^n;
            else
                s = (1-rho)/rho;
                aa = p*s; bb = (1-p)*s;
                pmf = exp(betaln(aa, bb+n) - betaln(aa, bb));
            end
            tstd = 0; tlan = 0;
            for x = 0:n
                if x > 0
                    if rho == 0
                        pmf = pmf * ((n-x+1)/x) * (p/(1-p));
                    else
                        pmf = pmf * ((n-x+1)/x) * ...
                            ((aa+x-1)/(bb+n-x));
                    end
                end
                ph = x/n;
                if ph < p0 - 3*se || ph > p0 + 3*se
                    tstd = tstd + pmf;
                end
                if ph < p0 - 3*sz*se || ph > p0 + 3*sz*se
                    tlan = tlan + pmf;
                end
            end
            if rep == 1
                al(1) = tstd; al(2) = tlan;
            else
                al(3) = tstd; al(4) = tlan;
            end
        end
        row = [p0 n rho sz al(1) al(2) 1/al(1) 1/al(2) ...
               al(1)/alpha0 al(3) al(4)];
        for j = 1:11, k = k + 1; V(k) = row(j); end
    end
  end
end

% ---------- (E) cost choice of L ----------
% p0=0.02, n=1000, rho=0.005, shift to 0.03.
% Synthetic prices: false-alarm investigation
% Cfa (varied below), 80 per subgroup a shift
% runs undetected, 2 shift episodes per 10000
% subgroups.  Cost per 10000 subgroups =
% 10000*alpha*Cfa + 2*80/power.
p0 = 0.02; n = 1000; rho = 0.005;
sz = sqrt(1 + (n-1)*rho);
se = sqrt(p0*(1-p0)/n);
s = (1-rho)/rho;
% store pmfs at p0 and 0.03
pmf0 = zeros(1, n+1); pmf1 = zeros(1, n+1);
for rep = 1:2
    p = p0;
    if rep == 2, p = 0.03; end
    aa = p*s; bb = (1-p)*s;
    pmf = exp(betaln(aa, bb+n) - betaln(aa, bb));
    for x = 0:n
        if x > 0
            pmf = pmf * ((n-x+1)/x) * ((aa+x-1)/(bb+n-x));
        end
        if rep == 1, pmf0(x+1) = pmf; else, pmf1(x+1) = pmf; end
    end
end
Ls = zeros(1, 13); alphas = zeros(1, 13); powers = zeros(1, 13);
for li = 1:13
    L = 2 + 0.25*(li-1);
    Ls(li) = L;
    a_ = 0; pw = 0;
    for x = 0:n
        ph = x/n;
        if ph < p0 - L*sz*se || ph > p0 + L*sz*se
            a_ = a_ + pmf0(x+1);
            pw = pw + pmf1(x+1);
        end
    end
    alphas(li) = a_; powers(li) = pw;
    cost = 10000*a_*300 + 160/pw;
    row = [L a_ pw 1/pw cost];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% plain chart (L=3, no sigma_z) at the same prices
a_ = 0; pw = 0;
for x = 0:n
    ph = x/n;
    if ph < p0 - 3*se || ph > p0 + 3*se
        a_ = a_ + pmf0(x+1);
        pw = pw + pmf1(x+1);
    end
end
row = [3 a_ pw 10000*a_*300 + 160/pw];
for j = 1:4, k = k + 1; V(k) = row(j); end
cfas = [75 300 1200];
for ci = 1:3
    bestL = 0; bestC = 0;
    for li = 1:13
        cost = 10000*alphas(li)*cfas(ci) + 160/powers(li);
        if li == 1 || cost < bestC
            bestC = cost; bestL = Ls(li);
        end
    end
    row = [cfas(ci) bestL bestC];
    for j = 1:3, k = k + 1; V(k) = row(j); end
end

% ---------- (F) sigma_z estimation uncertainty ----------
ms = [20 25 30 40 50 100];
for mi = 1:6
    m = ms(mi);
    flo = sqrt(chi2inv(0.05, m-1)/(m-1));
    fhi = sqrt(chi2inv(0.95, m-1)/(m-1));
    row = [m flo fhi 2*(1-normcdf(3*fhi)) ...
           2*(1-normcdf(3*flo))];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

for i = 1:k, fprintf('%.10g\n', V(i)); end
