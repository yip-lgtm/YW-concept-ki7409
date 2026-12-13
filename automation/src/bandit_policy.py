"""Learners for the live shadow bandit.

Two learners, both shadow-only (neither places an order):

HierarchicalThompson
    Thompson sampling over a three-level hierarchy:

        bucket  (arm + session)  ->  arm (strategy + ticker)
                                   ->  strategy
                                   ->  global prior

    Each level shrinks towards the level above it, so an arm with no
    evidence of its own inherits its strategy's estimate and a strategy
    with no evidence inherits the global prior. That is the point of
    the hierarchy: five of the strategies have no backtest data at all
    (B1, B1 3-in-1, OCS BTC 5m, TTrades, Argon Gold), and a flat
    per-arm prior would treat them as "no opinion" forever. The
    backtest prototype's hard-cut arms could not express that.

LinUCB
    Ridge-regression contextual bandit with an upper-confidence bonus.
    It replaces the hard-cut arm with a feature vector (strategy,
    ticker, ATR percentile, session, dollar direction, order flow,
    traffic light), so two arms with the same strategy but different
    contexts are not the same arm.

Both learners are rebuilt from the outcomes ledger rather than
accumulated in place, so the state can always be checked against the
raw outcomes, and so a decision can only ever see outcomes that had
already resolved (see live_shadow.rebuild_state).
"""
from __future__ import annotations

import hashlib
import math

import numpy as np

LOG_EPS = 1e-9


def _seed_from(text: str) -> int:
    digest = hashlib.sha256(str(text).encode("utf-8")).hexdigest()
    return int(digest[:12], 16)


class _Level:
    """One level of the hierarchy: a count and a reward sum."""

    __slots__ = ("n", "total")

    def __init__(self) -> None:
        self.n = 0.0
        self.total = 0.0

    @property
    def mean(self) -> float:
        return (self.total / self.n) if self.n > 0 else 0.0

    def observe(self, reward: float) -> None:
        self.n += 1.0
        self.total += float(reward)

    def to_dict(self) -> dict:
        return {"n": round(self.n, 4), "total": round(self.total, 6)}

    @classmethod
    def from_dict(cls, d: dict) -> "_Level":
        lv = cls()
        try:
            lv.n = float(d.get("n", 0) or 0)
            lv.total = float(d.get("total", 0) or 0)
        except Exception:
            pass
        return lv


class HierarchicalThompson:
    """Thompson sampling with hierarchical shrinkage.

    mu_bucket = (n_bucket * mean_bucket + kappa_bucket * mu_arm)
                / (n_bucket + kappa_bucket)
    mu_arm    = (n_arm * mean_arm + kappa_arm * mu_strategy)
                / (n_arm + kappa_arm)
    mu_strat  = (n_strat * mean_strat + prior_n * prior_mean)
                / (n_strat + prior_n)

    An arm with no observations of its own therefore sits exactly on its
    strategy's estimate, and a strategy with no observations sits on the
    global prior.
    """

    def __init__(self, prior_mean: float = 0.0, prior_n: float = 20.0,
                 sigma: float = 1.0, kappa_arm: float = 10.0,
                 kappa_bucket: float = 5.0, explore_scale: float = 1.0):
        self.prior_mean = float(prior_mean)
        self.prior_n = float(prior_n)
        self.sigma = float(sigma)
        self.kappa_arm = float(kappa_arm)
        self.kappa_bucket = float(kappa_bucket)
        self.explore_scale = float(explore_scale)
        self.buckets = {}
        self.arms = {}
        self.strategies = {}

    # -- learning ------------------------------------------------------
    def observe(self, arm: str, strategy: str, reward: float,
                bucket: str | None = None) -> None:
        self.strategies.setdefault(strategy, _Level()).observe(reward)
        self.arms.setdefault(arm, _Level()).observe(reward)
        if bucket:
            self.buckets.setdefault(bucket, _Level()).observe(reward)

    # -- inference -----------------------------------------------------
    def _mu_strategy(self, strategy: str) -> float:
        lv = self.strategies.get(strategy)
        if lv is None or lv.n <= 0:
            return self.prior_mean
        return (lv.total + self.prior_n * self.prior_mean) / (lv.n + self.prior_n)

    def _mu_arm(self, arm: str, strategy: str) -> float:
        lv = self.arms.get(arm)
        mu_strat = self._mu_strategy(strategy)
        if lv is None or lv.n <= 0:
            return mu_strat
        return (lv.total + self.kappa_arm * mu_strat) / (lv.n + self.kappa_arm)

    def posterior(self, arm: str, strategy: str,
                  bucket: str | None = None) -> tuple:
        mu_arm = self._mu_arm(arm, strategy)
        lv_b = self.buckets.get(bucket) if bucket else None
        n_arm = self.arms[arm].n if arm in self.arms else 0.0
        n_strat = (self.strategies[strategy].n
                   if strategy in self.strategies else 0.0)
        if lv_b is None or lv_b.n <= 0:
            mu = mu_arm
            n_eff = n_arm + n_strat + self.prior_n
        else:
            mu = (lv_b.total + self.kappa_bucket * mu_arm) / (
                lv_b.n + self.kappa_bucket)
            n_eff = n_arm + n_strat + lv_b.n + self.prior_n
        sd = self.sigma / math.sqrt(max(n_eff, LOG_EPS))
        return mu, sd

    def decide(self, arm: str, strategy: str, bucket: str | None = None,
               intent_id: str = "") -> dict:
        """Sample the posterior and decide. Deterministic per intent id."""
        mu, sd = self.posterior(arm, strategy, bucket)
        rng = np.random.default_rng(_seed_from(arm + "|" + str(bucket) + "|" + intent_id))
        sample = float(rng.normal(mu, sd * self.explore_scale))
        return {"take": bool(sample > 0), "score": round(sample, 5),
                "posterior_mean": round(mu, 5), "posterior_sd": round(sd, 5),
                "policy": "hier_ts"}

    # -- persistence ----------------------------------------------------
    def to_dict(self) -> dict:
        return {
            "prior_mean": self.prior_mean, "prior_n": self.prior_n,
            "sigma": self.sigma, "kappa_arm": self.kappa_arm,
            "kappa_bucket": self.kappa_bucket,
            "explore_scale": self.explore_scale,
            "buckets": {k: v.to_dict() for k, v in self.buckets.items()},
            "arms": {k: v.to_dict() for k, v in self.arms.items()},
            "strategies": {k: v.to_dict() for k, v in self.strategies.items()},
        }

    @classmethod
    def from_dict(cls, d: dict) -> "HierarchicalThompson":
        d = d or {}
        m = cls(
            prior_mean=float(d.get("prior_mean", 0.0)),
            prior_n=float(d.get("prior_n", 20.0)),
            sigma=float(d.get("sigma", 1.0)),
            kappa_arm=float(d.get("kappa_arm", 10.0)),
            kappa_bucket=float(d.get("kappa_bucket", 5.0)),
            explore_scale=float(d.get("explore_scale", 1.0)),
        )
        for name in ("buckets", "arms", "strategies"):
            for key, val in (d.get(name) or {}).items():
                getattr(m, name)[key] = _Level.from_dict(val)
        return m


class LinUCB:
    """Linear contextual bandit with a ridge prior and an UCB bonus."""

    def __init__(self, dim: int, alpha: float = 1.0, c: float = 0.5):
        self.dim = int(dim)
        self.alpha = float(alpha)
        self.c = float(c)
        self.A = np.eye(self.dim) * self.alpha
        self.b = np.zeros(self.dim)
        self.n = 0

    def observe(self, x, reward: float) -> None:
        xv = np.asarray(x, dtype=float)
        self.A += np.outer(xv, xv)
        self.b += xv * float(reward)
        self.n += 1

    def _solve(self, x):
        try:
            return np.linalg.solve(self.A, self.b)
        except np.linalg.LinAlgError:
            return np.linalg.lstsq(self.A, self.b, rcond=None)[0]

    def score(self, x) -> dict:
        xv = np.asarray(x, dtype=float)
        theta = self._solve(xv)
        mean = float(xv @ theta)
        try:
            inv = np.linalg.inv(self.A)
            var = float(xv @ inv @ xv)
        except np.linalg.LinAlgError:
            var = 0.0
        bonus = self.c * math.sqrt(max(var, 0.0))
        return {"mean": mean, "bonus": bonus, "total": mean + bonus,
                "var": var}

    def decide(self, x, intent_id: str = "") -> dict:
        s = self.score(x)
        return {"take": bool(s["total"] > 0), "score": round(s["total"], 5),
                "posterior_mean": round(s["mean"], 5),
                "posterior_sd": round(s["bonus"], 5),
                "policy": "linucb"}

    def to_dict(self) -> dict:
        return {"dim": self.dim, "alpha": self.alpha, "c": self.c, "n": self.n,
                "A": [[round(float(v), 8) for v in row] for row in self.A],
                "b": [round(float(v), 8) for v in self.b]}

    @classmethod
    def from_dict(cls, d: dict) -> "LinUCB":
        d = d or {}
        m = cls(dim=int(d.get("dim", 1)),
                alpha=float(d.get("alpha", 1.0)),
                c=float(d.get("c", 0.5)))
        try:
            A = np.array(d.get("A") or [], dtype=float)
            b = np.array(d.get("b") or [], dtype=float)
            if A.size:
                m.A = A
            if b.size:
                m.b = b
            m.n = int(d.get("n", 0) or 0)
        except Exception:
            pass
        return m


class Vocabulary:
    """Growing one-hot vocabulary for strategies and tickers.

    The LinUCB weight vector is positional, so the vocabulary has to be
    part of the persisted state: an index that moves between runs would
    silently re-label the learned weights.
    """

    def __init__(self, strategies=None, tickers=None):
        self.strategies = list(strategies or [])
        self.tickers = list(tickers or [])

    def _index(self, vocab, value) -> int:
        if value not in vocab:
            vocab.append(value)
        return vocab.index(value)

    def encode(self, strategy: str, ticker: str) -> tuple:
        return (self._index(self.strategies, strategy or "?"),
                self._index(self.tickers, ticker or "?"))

    def to_dict(self) -> dict:
        return {"strategies": list(self.strategies),
                "tickers": list(self.tickers)}

    @classmethod
    def from_dict(cls, d: dict) -> "Vocabulary":
        d = d or {}
        return cls(d.get("strategies"), d.get("tickers"))
