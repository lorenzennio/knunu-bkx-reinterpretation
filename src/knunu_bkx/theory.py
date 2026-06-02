import numpy as np


class null_pred:
    """SM prediction from arXiv:2207.12468."""

    def __init__(self):
        self.mB_par = 5.279495
        self.mK_par = 0.4956440
        self.mBsstar_par = 5.4158
        self.N_par = 3
        self.logsB_par = 1.304

        gf = 1.1663787e-5
        alpha_ew = 1 / 127.952
        xt = 1.468
        sin2_theta = 0.23124
        vv = 0.04185
        tau = 1.638e-12 / 6.58211e-25
        pi = np.pi

        self.f_par = (
            gf**2
            * alpha_ew**2
            * xt**2
            / (32 * pi**5 * sin2_theta**2)
            * tau
            * vv**2
        )
        self.ff_par = [0.2545, -0.71, 0.32]

    def z_B_par(self, qsq):
        t_plus = (self.mB_par + self.mK_par) ** 2
        t_0 = 0
        z = (np.sqrt(t_plus - qsq) - np.sqrt(t_plus - t_0)) / (
            np.sqrt(t_plus - qsq) + np.sqrt(t_plus - t_0)
        )
        if isinstance(z, np.ndarray):
            z[qsq == 0] = 0
        elif qsq == 0:
            z = 0
        return z

    def fplus_par(self, qsq, apB):
        pole = 1 / (1 - qsq / self.mBsstar_par**2)
        fp = 0
        z = self.z_B_par(qsq)
        for n in range(self.N_par):
            fp += apB[n] * (
                z**n
                - (n / self.N_par) * (-1) ** (n - self.N_par) * z**self.N_par
            )
        fp *= pole * self.logsB_par
        return fp

    def lam(self, a, b, c):
        return a**2 + b**2 + c**2 - 2 * (a * b + b * c + a * c)

    def distribution(self, q2, a=None):
        if a is None:
            a = self.ff_par
        return (
            self.f_par
            * self.lam(self.mB_par**2, self.mK_par**2, q2) ** (3 / 2)
            / (2 * self.mB_par) ** 3
            * self.fplus_par(q2, a) ** 2
        )


class alt_pred:
    """SM plus BKX Breit-Wigner contribution for a fixed width."""

    def __init__(self, width, ff_pars=None):
        if ff_pars is not None:
            self.SM = lambda q2: null_pred().distribution(q2, ff_pars)
        else:
            self.SM = null_pred().distribution
        self.norm = 1e-6
        self.width = width

    def breitwigner(self, energy2, mass, width):
        k = (mass * width) / (np.pi / 2 + np.arctan(mass / width))
        return k / ((energy2 - mass**2) ** 2 + mass**2 * width**2)

    def distribution(self, q2, mass, NPscale, SMscale):
        return SMscale * self.SM(q2) + NPscale * self.norm * self.breitwigner(
            q2, mass, self.width
        )

