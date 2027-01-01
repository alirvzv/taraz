#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1488 lane B guard: nlpredci.

Oracles independent of the implementation path: hand
closed-form delta for a linear model with a known CovB
(g = [1 x], var = g' CovB g, t critical from scipy.stats in
the test), exact MSE additivity between 'curve' and
'observation', the Scheffe multiplier sqrt(p*F), Jacobian
form against CovB = MSE*inv(J'J) arithmetic done here, and
end-to-end nlinfit + nlparci consistency (at x=0 the curve
delta equals the nlparci half-width for beta(1)).
"""
import math
import unittest

import numpy as np
from scipy import stats as st

import mr


def run(src):
    return mr.run_source(src).env


def mat(env, name):
    return np.asarray(env[name], dtype=float)


# Gholam: مدل خطی با CovB معلوم؛ R شش‌تایی و p=2 پس df=4.
LIN = ("f=@(b,x) b(1)+b(2)*x(:,1);"
       "R=[0.3;-0.1;0.2;-0.4;0.1;-0.1];"
       "C=[0.04 0.01;0.01 0.09];")


def lin_var(x):
    # var = [1 x] C [1;x] = 0.04 + 0.02x + 0.09x^2
    return 0.04 + 0.02 * x + 0.09 * x ** 2


class Test1488b(unittest.TestCase):
    def test_covar_linear_closed_form(self):
        env = run(LIN + "[yp,d]=nlpredci(f,[0;1;3],[1;2],R,"
                  "'Covar',C)")
        x = np.array([0.0, 1.0, 3.0])
        np.testing.assert_allclose(mat(env, "yp").ravel(),
                                   1 + 2 * x, rtol=1e-12)
        tcrit = st.t.ppf(0.975, 4)
        np.testing.assert_allclose(
            mat(env, "d").ravel(),
            tcrit * np.sqrt(lin_var(x)), rtol=1e-9)

    def test_observation_mse_additivity_given_mse(self):
        env = run(LIN + "[yc,dc]=nlpredci(f,[0;1;3],[1;2],R,"
                  "'Covar',C);"
                  "[yo,do]=nlpredci(f,[0;1;3],[1;2],R,"
                  "'Covar',C,'PredOpt','observation',"
                  "'MSE',0.25)")
        dc, do = mat(env, "dc").ravel(), mat(env, "do").ravel()
        self.assertTrue(np.all(do > dc))
        tcrit = st.t.ppf(0.975, 4)
        np.testing.assert_allclose(do ** 2 - dc ** 2,
                                   tcrit ** 2 * 0.25,
                                   rtol=1e-12)

    def test_observation_mse_estimated_from_residuals(self):
        # Gholam: MSE برآوردی sum(R.^2)/df با R معلوم.
        env = run(LIN + "[yc,dc]=nlpredci(f,1,[1;2],R,"
                  "'Covar',C);"
                  "[yo,do]=nlpredci(f,1,[1;2],R,'Covar',C,"
                  "'PredOpt','observation')")
        sse = 0.09 + 0.01 + 0.04 + 0.16 + 0.01 + 0.01
        mse = sse / 4
        tcrit = st.t.ppf(0.975, 4)
        self.assertAlmostEqual(
            float(mat(env, "do")[0, 0] ** 2
                  - mat(env, "dc")[0, 0] ** 2),
            tcrit ** 2 * mse, places=12)

    def test_jacobian_form_and_covar_equivalence(self):
        # Gholam: J طرح x=0..4 و R با SSE=0.14؛ df=3.
        env = run("f=@(b,x) b(1)+b(2)*x(:,1);"
                  "J=[ones(5,1) (0:4)'];"
                  "R=[0.2;-0.1;-0.2;-0.1;0.2];"
                  "[yj,dj]=nlpredci(f,[2;5],[1;2],R,"
                  "'Jacobian',J);"
                  "C=(0.14/3)*inv(J'*J);"
                  "[yc,dc]=nlpredci(f,[2;5],[1;2],R,"
                  "'Covar',C)")
        mse = 0.14 / 3
        # inv(J'J) = inv([5 10;10 30]) = [30 -10;-10 5]/50
        covb = mse / 50 * np.array([[30, -10], [-10, 5]],
                                   dtype=float)
        var = np.array([np.array([1.0, x]) @ covb
                        @ np.array([1.0, x]) for x in (2, 5)])
        tcrit = st.t.ppf(0.975, 3)
        np.testing.assert_allclose(mat(env, "dj").ravel(),
                                   tcrit * np.sqrt(var),
                                   rtol=1e-9)
        np.testing.assert_allclose(mat(env, "dj"),
                                   mat(env, "dc"), rtol=1e-12)
        np.testing.assert_allclose(mat(env, "yj").ravel(),
                                   [5.0, 11.0], rtol=1e-12)

    def test_simopt_scheffe_multiplier(self):
        env = run(LIN + "[y1,d1]=nlpredci(f,[0;1;3],[1;2],R,"
                  "'Covar',C);"
                  "[y2,d2]=nlpredci(f,[0;1;3],[1;2],R,"
                  "'Covar',C,'SimOpt','on')")
        d1, d2 = mat(env, "d1").ravel(), mat(env, "d2").ravel()
        self.assertTrue(np.all(d2 >= d1))
        crit = math.sqrt(2 * st.f.ppf(0.95, 2, 4))
        x = np.array([0.0, 1.0, 3.0])
        np.testing.assert_allclose(
            d2, crit * np.sqrt(lin_var(x)), rtol=1e-9)

    def test_alpha(self):
        env = run(LIN + "[yp,d]=nlpredci(f,1,[1;2],R,"
                  "'Covar',C,'Alpha',0.10)")
        self.assertAlmostEqual(
            float(mat(env, "d")[0, 0]),
            st.t.ppf(0.95, 4) * math.sqrt(lin_var(1.0)),
            places=10)

    def test_legacy_positional_form(self):
        env = run("f=@(b,x) b(1)+b(2)*x(:,1);"
                  "J=[ones(5,1) (0:4)'];"
                  "R=[0.2;-0.1;-0.2;-0.1;0.2];"
                  "[y1,d1]=nlpredci(f,[2;5],[1;2],R,J);"
                  "[y2,d2]=nlpredci(f,[2;5],[1;2],R,"
                  "'Jacobian',J);"
                  "[y3,d3]=nlpredci(f,[2;5],[1;2],R,J,0.05,"
                  "'on','observation');"
                  "[y4,d4]=nlpredci(f,[2;5],[1;2],R,"
                  "'Jacobian',J,'SimOpt','on',"
                  "'PredOpt','observation')")
        np.testing.assert_allclose(mat(env, "d1"),
                                   mat(env, "d2"), rtol=1e-12)
        np.testing.assert_allclose(mat(env, "d3"),
                                   mat(env, "d4"), rtol=1e-12)
        self.assertTrue(np.all(mat(env, "d3")
                               > mat(env, "d1")))

    def test_nonlinear_gradient_hand(self):
        # Gholam: مدل نمایی؛ g در x برابر
        # [exp(0.5x), 2x*exp(0.5x)] و CovB قطری معلوم.
        env = run("f=@(b,x) b(1)*exp(b(2)*x(:,1));"
                  "[yp,d]=nlpredci(f,[0;2],[2;0.5],"
                  "[0.1;-0.2;0.15;-0.05;0.1;0],"
                  "'Covar',[0.04 0;0 0.01])")
        np.testing.assert_allclose(mat(env, "yp").ravel(),
                                   [2.0, 2 * math.e], rtol=1e-12)
        var = np.array([0.04,
                        0.04 * math.e ** 2
                        + 0.01 * (4 * math.e) ** 2])
        np.testing.assert_allclose(
            mat(env, "d").ravel(),
            st.t.ppf(0.975, 4) * np.sqrt(var), rtol=1e-8)

    def test_end_to_end_nlinfit_nlparci(self):
        # Gholam: همان دادهٔ خطی تست فاز ۱۸۵؛ nlinfit، J را
        # برمی‌گرداند و در x=0 دلتای منحنی نیم‌پهنای nlparci
        # برای beta(1) است.
        env = run("x=(0:4)';"
                  "y=1+2*x+[0.2;-0.1;-0.2;-0.1;0.2];"
                  "f=@(b,X) b(1)+b(2)*X(:,1);"
                  "[beta,R,J,CovB,MSE]=nlinfit(x,y,f,[0;0]);"
                  "[yp,d]=nlpredci(f,[0;2;5],beta,R,"
                  "'Jacobian',J);"
                  "ci=nlparci(beta,R,'covar',CovB)")
        np.testing.assert_allclose(mat(env, "yp").ravel(),
                                   [1.0, 5.0, 11.0], atol=1e-9)
        mse = 0.14 / 3
        covb = mse / 50 * np.array([[30, -10], [-10, 5]],
                                   dtype=float)
        var = np.array([np.array([1.0, v]) @ covb
                        @ np.array([1.0, v]) for v in (0, 2, 5)])
        np.testing.assert_allclose(
            mat(env, "d").ravel(),
            st.t.ppf(0.975, 3) * np.sqrt(var), rtol=1e-8)
        ci = mat(env, "ci")
        self.assertAlmostEqual(float(mat(env, "d")[0, 0]),
                               float((ci[0, 1] - ci[0, 0]) / 2),
                               places=9)

    def test_single_output_is_ypred(self):
        env = run(LIN + "yp=nlpredci(f,[0;1],[1;2],R,"
                  "'Covar',C)")
        np.testing.assert_allclose(mat(env, "yp").ravel(),
                                   [1.0, 3.0], rtol=1e-12)

    def test_errors(self):
        bad = [
            # Gholam: نه Covar نه Jacobian
            LIN + "[y,d]=nlpredci(f,1,[1;2],R)",
            # Gholam: هر دو با هم
            LIN + "[y,d]=nlpredci(f,1,[1;2],R,'Covar',C,"
                  "'Jacobian',ones(6,2))",
            LIN + "[y,d]=nlpredci(f,1,[1;2],R,'Covar',C,"
                  "'Alpha',2)",
            LIN + "[y,d]=nlpredci(f,1,[1;2],R,'Covar',C,"
                  "'PredOpt','mean')",
            LIN + "[y,d]=nlpredci(f,1,[1;2],R,'Covar',C,"
                  "'SimOpt','yes')",
            LIN + "[y,d]=nlpredci(f,1,[1;2],R,'Covar',0.25)",
            LIN + "[y,d]=nlpredci(f,1,[1;2],R,"
                  "'Jacobian',ones(5,2))",
            # Gholam: df=0
            LIN + "[y,d]=nlpredci(f,1,[1;2],[0.1;0.2],"
                  "'Covar',C)",
            LIN + "[y,d]=nlpredci(f,1,[1;2],R,'Covar',C,"
                  "'Weights',1)",
            "[y,d]=nlpredci(3,1,[1;2],[0.1;-0.1;0.2],"
            "'Covar',eye(2))",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                run(src)

    def test_registry_and_help(self):
        self.assertIn("nlpredci", mr.BUILTINS)
        env = run("h=help('nlpredci')")
        self.assertTrue(str(env["h"]))


if __name__ == "__main__":
    unittest.main()
