#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1198 guard: numerical integration + ODE/BVP/DDE/PDE solvers
(Lane 2).

Last dedicated fuzz pass over this surface was step 306 (integral/quad
family + ODE basics), ~892 steps ago; BVP/DDE/pdepe last at step 234.
Recent families (clustering 1192, supervised ML 1185, hypothesis tests
1178, distributions 1171, wavelet 1166, control 1159, finance 1153,
optimization 1147, image 1140, geometry 1135, categorical 1130, table
1126, signal 1115, graph 1110, datetime 1105) do not cover it.

Witness: fuzz/fuzz1198.py (seed 11981198) -- 1,350 cases, 3,425
compared elements, 200 mismatches in 7 defect classes (D02-D04,
D06-D09).
Green with 0 mismatches: D01 integral/integral2/integral3/quadgk/
quad/quadl/quadv/quad2d/dblquad/triplequad closed forms (singular,
infinite, waypoint, ArrayValued, function bounds, Method), trapz/
cumtrapz vs NumPy, ode45/ode23/ode113/ode78/ode89 decay/logistic/
oscillator/tspan-points/backward at tight tolerance, ode15s/ode23s/
ode23t/ode23tb stiff decay and Prothero-Robinson, ode15i core,
single events with direction, deval, odextend, odeset/odeget
roundtrip and merge, MaxStep, constant Mass, NonNegative, sol core
fields, bvp4c/bvp5c sine/exponential/polynomial, bvpinit function
guess, bvpset/bvpget, dde23 method-of-steps/two-lags/history
function, pdepe heat eigenmode (loose spatial tolerance); and D05
vector-valued multiple events (30/30, no defect).
Oracle-proven: closed-form integrals and ODE/BVP/DDE solutions,
NumPy trapz, SciPy quad, implicit-function Mass solutions.
Doc-assumed (no live MATLAB): ode15i odeset options struct,
singular-Mass DAE in ode15s/ode23t, quadgk complex waypoints,
bvp4c/bvp5c unknown parameters, dde23 sol.xe/ye/ie and ddeget,
sol.idata presence, sol.stats only with Stats on, absence of sol.yp.
Not asserted: error text, step counts, stats contents, OutputFcn
call sequence, bvpset SingularTerm (probe exceeded 20 s, uncounted).

TestOdeGreen1198 pins correct behaviour.
TestOdeDefects1198 pins the defect classes as expectedFailure:
  D02 ode15i rejects every odeset options struct, leaking an internal
      'Alpha', 0.01 pair in the error (30).
  D03 implicit solvers (ode15s/ode23s/ode23t/ode23tb) freeze a
      function-valued Mass at the initial point: Mass @(t,y)1+t gives
      exp(-1) instead of 1/2, @(t,y)1+y gives exp(-1/2) instead of
      0.5671432904 (40) -- largest class.
  D04 singular-Mass index-1 DAE unsupported in ode15s/ode23t (30).
  D06 quadgk complex Waypoints (contour) rejected (20).
  D07 bvp4c/bvp5c unknown-parameter form fails with singular
      Jacobian (20).
  D08 dde23 sol has no xe/ye/ie event fields; ddeget undefined (30).
  D09 sol.idata missing, sol.stats present without Stats on, and
      non-MATLAB sol.yp present (30).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-8):
    return np.allclose(np.asarray(got, dtype=float).ravel(),
                       np.asarray(want, dtype=float).ravel(),
                       rtol=tol, atol=tol, equal_nan=True)


class TestOdeGreen1198(unittest.TestCase):
    def test_integral_family(self):
        self.assertTrue(close(val("y=integral(@(x)exp(-x.^2),0,inf);"),
                              [np.sqrt(np.pi) / 2], tol=1e-9))
        self.assertTrue(close(
            val("y=integral2(@(x,y)1./sqrt(x+y),0,1,0,1);"),
            [4.0 / 3.0 * (2 ** 1.5 - 2)], tol=1e-7))
        self.assertTrue(close(val("y=trapz([0 1 3],[0 1 9]);"), [10.5]))
        self.assertTrue(close(
            val("[q,fc]=quad(@(x)sin(x),0,pi); y=[q;double(fc>0)];"),
            [2.0, 1.0], tol=1e-8))

    def test_ode_solvers(self):
        tight = "odeset('RelTol',1e-10,'AbsTol',1e-12)"
        for solver in ["ode45", "ode23", "ode113", "ode78", "ode89"]:
            self.assertTrue(close(
                val(f"[t,y]={solver}(@(t,y)-y,[0 1],1,{tight}); y=y(end);"),
                [np.exp(-1.0)], tol=1e-7), solver)
        for solver in ["ode15s", "ode23s", "ode23t", "ode23tb"]:
            self.assertTrue(close(
                val(f"[t,y]={solver}(@(t,y)-1000*(y-cos(t))-sin(t),"
                    f"[0 1],1,{tight}); y=y(end);"),
                [np.cos(1.0)], tol=1e-6), solver)
        self.assertTrue(close(
            val("[t,y]=ode15i(@(t,y,yp)yp+y,[0 1],1,-1); y=y(end);"),
            [np.exp(-1.0)], tol=1e-5))

    def test_events_deval_bvp_dde(self):
        self.assertTrue(close(
            val("[t,y,te,ye,ie]=ode45(@(t,y)-y,[0 5],1,"
                "odeset('Events',@(t,y)deal([y-0.5;y-0.25],[0;0],[0;0]),"
                "'RelTol',1e-10,'AbsTol',1e-12)); y=[te(:);ie(:)];"),
            [np.log(2), np.log(4), 1, 2], tol=1e-7))
        self.assertTrue(close(
            val("sol=bvp4c(@(x,y)[y(2);-y(1)],@(ya,yb)[ya(1);yb(1)-1],"
                "bvpinit(linspace(0,pi/2,5),[0 1]));"
                " y=deval(sol,pi/4); y=y(1);"),
            [np.sin(np.pi / 4)], tol=1e-4))
        self.assertTrue(close(
            val("sol=dde23(@(t,y,Z)-Z(:,1),1,1,[0 2],"
                "ddeset('RelTol',1e-10,'AbsTol',1e-12)); y=deval(sol,1.5);"),
            [-0.375], tol=1e-7))


class TestOdeDefects1198(unittest.TestCase):
    @unittest.expectedFailure
    def test_d02_ode15i_options(self):
        self.assertTrue(close(
            val("[t,y]=ode15i(@(t,y,yp)yp+y,[0 1],1,-1,"
                "odeset('RelTol',1e-9)); y=y(end);"),
            [np.exp(-1.0)], tol=1e-6))

    @unittest.expectedFailure
    def test_d03_mass_function_frozen(self):
        self.assertTrue(close(
            val("o=odeset('Mass',@(t,y)1+t);"
                " [t,y]=ode15s(@(t,y)-y,[0 1],1,o); y=y(end);"),
            [0.5], tol=1e-5))
        self.assertTrue(close(
            val("o=odeset('Mass',@(t,y)1+y);"
                " [t,y]=ode23s(@(t,y)-y,[0 1],1,o); y=y(end);"),
            [0.5671432904097894], tol=1e-5))

    @unittest.expectedFailure
    def test_d04_singular_mass_dae(self):
        y1 = (1 - np.exp(-2.0)) / 2.0
        self.assertTrue(close(
            val("o=odeset('Mass',[1 0;0 0],'MassSingular','yes');"
                " [t,y]=ode15s(@(t,y)[-y(1)+y(2);y(1)+y(2)-1],"
                "[0 1],[0;1],o); y=y(end,:)';"),
            [y1, 1 - y1], tol=1e-5))

    @unittest.expectedFailure
    def test_d06_quadgk_complex_waypoints(self):
        self.assertTrue(close(
            val("q=quadgk(@(z)1./z,1,-1,'Waypoints',1i);"
                " y=[real(q);imag(q)];"),
            [0.0, np.pi], tol=1e-8))

    @unittest.expectedFailure
    def test_d07_bvp_unknown_parameter(self):
        self.assertTrue(close(
            val("sol=bvp4c(@(x,y,p)[y(2);-p*y(1)],"
                "@(ya,yb,p)[ya(1);yb(1);ya(2)-1],"
                "bvpinit(linspace(0,1,10),[0 1],10)); y=sol.parameters;"),
            [np.pi ** 2], tol=1e-4))

    @unittest.expectedFailure
    def test_d08_dde_event_fields_ddeget(self):
        self.assertTrue(close(
            val("sol=dde23(@(t,y,Z)-Z(:,1),1,1,[0 2],"
                "ddeset('Events',@(t,y)deal(y-0.5,1,0))); y=sol.xe;"),
            [0.5], tol=1e-7))
        self.assertTrue(close(
            val("o=ddeset('RelTol',1e-7); y=ddeget(o,'RelTol');"),
            [1e-7], tol=1e-12))

    @unittest.expectedFailure
    def test_d09_sol_fields(self):
        self.assertTrue(close(
            val("sol=ode45(@(t,y)-y,[0 1],1);"
                " y=[double(isfield(sol,'idata'));"
                "double(isfield(sol,'stats'));"
                "double(isfield(sol,'yp'))];"),
            [1.0, 0.0, 0.0]))


if __name__ == "__main__":
    unittest.main()
