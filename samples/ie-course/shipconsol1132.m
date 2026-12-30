% Shipment consolidation / vehicle dispatching (step
% 1132): twelve orders become ready through the day at
% a distribution dock; which orders share a truck, and
% when does each truck leave?  The course set holds
% vehicle routing, inventory routing and trip chaining,
% but never this dock question behind them.  Its
% defining lesson is that consolidation is bin packing
% over time, not a queue discipline: an order skipped
% by one truck is the piece that fills a later truck
% exactly, while the dock rules -- load FIFO until the
% next order does not fit, dispatch on a fixed clock,
% dispatch when the oldest order has waited two hours
% -- strand capacity and buy extra trucks.
%
% Model, all data synthetic and stated below.  Ready
% time in hours from 06:00, size in pallets, orders
% indivisible (never split across trucks).  A truck
% carries at most 10 pallets, costs 180 fixed per
% dispatch, and leaves when its last order is ready --
% later only adds holding, earlier is impossible.
% Holding (dock space plus service penalty) is 4 per
% pallet-hour waited.  Routing after dispatch is
% outside the model: it cannot rank consolidations.
%   order  ready  pallets
%   1      0.5    3
%   2      1.5    4
%   3      2.0    4
%   4      2.5    7
%   5      4.0    6
%   6      4.5    6
%   7      8.0    4
%   8      9.5    4
%   9      10.5   3
%   10     11.0   2
%   11     11.5   2
%   12     12.0   5
%
% Exact solver: shipconsol (ext/misc/ext_ie1132.py),
% set partition over order subsets.  The guard test
% and fuzz witness certify the optimum with an
% independent MILP set partition and with brute-force
% partition enumeration on seeded small instances.
%
% The optimum is 1098 with 5 trucks, every truck
% exactly full at 10 pallets: 1+4 leaves 2.5, 2+5
% leaves 4.0, 3+6 leaves 4.5, 7+8+10 leaves 11.0,
% 9+11+12 leaves 12.0.  Five is also the capacity
% bound -- 50 pallets on 10-pallet trucks -- so no
% consolidation can use fewer trucks, and this one
% attains it while paying 198 of holding.  Note what
% it does in the morning: order 1 (3 pallets) waits
% for order 4 (7) and orders 2 and 3 each wait for a
% 6, instead of riding together at once.  All three
% dock rules lose.  FIFO loading needs 7 trucks and
% costs 1390 (+26.6%): it pairs 1+2, then 3, 4, 5
% each ride alone because the next order never fits
% the space left.  The fixed two-hour clock needs 9
% trucks and costs 1762 (+60.5%): the clock, not the
% load, decides, and half-empty trucks leave on time.
% The two-hour max-wait rule needs 8 trucks and costs
% 1492 (+35.9%): no order waits long, and the dock
% pays for three extra dispatches to prove it.  The
% queue is not the packing.
%
% Scenarios, each re-solved exactly.  A 12-pallet
% truck: 986 with 5 trucks, and now FIFO nearly
% catches up (1006) -- capacity slack erases the
% packing advantage.  Holding tripled to 12 per
% pallet-hour (a service-critical day): 1440 with 7
% trucks; waiting for the perfect fill no longer pays
% and orders 5, 6, 7 ride alone.  Dispatch cheapened
% to 60 (a spot-market day): 480 with the same 7
% trucks -- cheap trucks are bought instead of
% patience.  A rush order 13, ready 6.0 with 4
% pallets, is added: 1242 with 6 trucks, the rush
% order pairing with order 6 and the morning
% re-pairing around it.
orders = [0.5 3; 1.5 4; 2 4; 2.5 7; 4 6; 4.5 6; ...
          8 4; 9.5 4; 10.5 3; 11 2; 11.5 2; 12 5];
params = [10 180 4];

fprintf('PARAM orders %d capacity %d fixed %d holding %d\n', ...
        size(orders, 1), params(1), params(2), params(3));
[assign, cost, veh, dispatch, info] = ...
    shipconsol(orders, params);
fprintf('OPT cost %.0f vehicles %d holding %.0f\n', ...
        cost, veh, info(3));
fprintf('ASSIGN %s\n', sprintf('%d ', assign));
for v = 1:veh
    members = [];
    load = 0;
    for i = 1:size(orders, 1)
        if assign(i) == v
            members = [members i];
            load = load + orders(i, 2);
        end
    end
    fprintf('TRUCK %d dispatch %.1f load %d orders %s\n', ...
            v, dispatch(v), load, sprintf('%d ', members));
end

[fv, fc] = dockrule(orders, params, 1);
fprintf('HEUR fifo vehicles %d cost %.0f\n', fv, fc);
[iv, ic] = dockrule(orders, params, 2);
fprintf('HEUR interval vehicles %d cost %.0f\n', iv, ic);
[mv, mc] = dockrule(orders, params, 3);
fprintf('HEUR maxwait vehicles %d cost %.0f\n', mv, mc);

[a2, c2, v2] = shipconsol(orders, [12 180 4]);
fprintf('SCEN bigtruck cost %.0f vehicles %d assign %s\n', ...
        c2, v2, sprintf('%d ', a2));
[a2, c2, v2] = shipconsol(orders, [10 180 12]);
fprintf('SCEN holding12 cost %.0f vehicles %d assign %s\n', ...
        c2, v2, sprintf('%d ', a2));
[a2, c2, v2] = shipconsol(orders, [10 60 4]);
fprintf('SCEN cheapdispatch cost %.0f vehicles %d assign %s\n', ...
        c2, v2, sprintf('%d ', a2));
orders13 = [orders; 6 4];
[a2, c2, v2] = shipconsol(orders13, params);
fprintf('SCEN rush cost %.0f vehicles %d assign %s\n', ...
        c2, v2, sprintf('%d ', a2));

function [vehicles, cost] = dockrule(orders, params, mode)
    % Dock rules on the same known orders.  Mode 1 FIFO
    % loading: take orders in ready order while they
    % fit, dispatch at the last included ready time.
    % Mode 2 fixed clock: every 2 hours dispatch all
    % waiting orders packed FIFO into as many trucks
    % as needed, at the clock time.  Mode 3 max wait:
    % a truck takes the oldest waiting order plus
    % later FIFO orders ready within 2 hours of it
    % while they fit, dispatch at the last included
    % ready time.
    n = size(orders, 1);
    capacity = params(1);
    fixed = params(2);
    holding = params(3);
    vehicles = 0;
    cost = 0;
    if mode == 1
        i = 1;
        while i <= n
            load = 0;
            j = i;
            while j <= n && load + orders(j, 2) <= capacity
                load = load + orders(j, 2);
                j = j + 1;
            end
            t = orders(j - 1, 1);
            vehicles = vehicles + 1;
            cost = cost + fixed;
            for k = i:j - 1
                cost = cost + holding * orders(k, 2) ...
                       * (t - orders(k, 1));
            end
            i = j;
        end
    elseif mode == 2
        horizon = orders(n, 1);
        epoch = 2;
        i = 1;
        while i <= n
            if epoch > horizon
                epoch = horizon;
            end
            % all orders ready by this epoch ship now
            j = i;
            while j <= n && orders(j, 1) <= epoch
                j = j + 1;
            end
            k = i;
            while k < j
                load = 0;
                m = k;
                while m < j && load + orders(m, 2) <= capacity
                    load = load + orders(m, 2);
                    m = m + 1;
                end
                vehicles = vehicles + 1;
                cost = cost + fixed;
                for q = k:m - 1
                    cost = cost + holding * orders(q, 2) ...
                           * (epoch - orders(q, 1));
                end
                k = m;
            end
            i = j;
            epoch = epoch + 2;
        end
    else
        i = 1;
        while i <= n
            load = orders(i, 2);
            j = i + 1;
            while j <= n && orders(j, 1) <= orders(i, 1) + 2 ...
                    && load + orders(j, 2) <= capacity
                load = load + orders(j, 2);
                j = j + 1;
            end
            t = orders(j - 1, 1);
            vehicles = vehicles + 1;
            cost = cost + fixed;
            for k = i:j - 1
                cost = cost + holding * orders(k, 2) ...
                       * (t - orders(k, 1));
            end
            i = j;
        end
    end
end
