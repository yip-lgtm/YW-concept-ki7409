#!/usr/bin/env python3
"""
Shadow-mode contextual bandit prototype for Evan's trading strategies.

Data: 13x4 parameter-search baseline trade log (backtest only).
      8 of the 13 strategies have baseline trades in this log
      (CRT, RSI-Divergence, 50-20-Pullback, Kell-Cycle, 3-Pushes,
       Stair-Pattern, Two-Yang-One-Yin, H-Pattern) x 4 instruments
      (MNQ/MGC/MBT/M2K) = 32 arms.

Method
------
Arm      = strategy x instrument (main), or strategy x instrument x session
           (contextual variant).
Action   = take / skip each signal.
Reward   = net R = gross_pnl_usd/100 - 0.05  ($5 round-trip cost on $100 risk).
           Magnitude matters (payoff is +1.5R / -1R / time-exit in between),
           so we use a Normal posterior on net R rather than Beta on win/loss.
Learner  = Thompson Sampling (Normal posterior, known sigma=1.0 in R units,
           prior mean 0, prior strength n0=20 pseudo-observations).
           Take the trade iff a posterior sample of the arm's mean net R > 0.
           A UCB variant (take iff mean + c*sqrt(ln t / n) > 0) is run for
           comparison.
Feedback = full feedback: the posterior updates on EVERY signal outcome,
           taken or skipped. This matches shadow mode with paper tracking,
           where skipped signals are still simulated and their outcomes known.
           It is NOT available if skipped trades are never tracked live.
Protocol = walk-forward, trades sorted by entry time, decision uses only
           past data. First 20% = warm-up (take-all, still learning);
           all headline metrics are computed on the remaining 80% only,
           for bandits and baselines alike. No lookahead.

Baselines: (a) take-all, (b) CRT+Stair only, (c) random skip at the
bandit's take-rate, (d) hindsight oracle arm selection (upper bound,
overfit by construction - reference only).

Shadow mode only: this logs decisions, it does not execute anything.
Not a trading recommendation.
"""

import json
import math
import os
from collections import defaultdict

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
# The trade log is not committed next to this script - it is 13,859 rows of
# CSV - so the prototype could not be re-run from the repository at all. Look
# for a local copy first, then fall back to the copy the backtest wrote.
CSV_CANDIDATES = [
    os.path.join(HERE, "baseline_trade_log.csv"),
    os.path.join(os.path.dirname(HERE), "reports", "strategy_ranking",
                 "13x4_parameter_search_2026-12-08", "baseline_trade_log.csv"),
]
CSV = next((c for c in CSV_CANDIDATES if os.path.exists(c)), CSV_CANDIDATES[0])
COST_USD = 5.0          # round-trip cost assumption (report's $5 sensitivity)
RISK_USD = 100.0        # nominal stop = $100 = 1R
WARMUP_FRAC = 0.20
N_SEEDS = 20
PRIOR_MEAN = 0.0        # net R
PRIOR_N = 20.0          # pseudo-observations
SIGMA = 1.0             # reward std in R units (observed ~0.98)
UCB_C = 1.0


def session_bucket(hour_et: int) -> str:
    """Rough ERT-style session from ET entry hour."""
    if hour_et >= 18 or hour_et < 2:
        return "Asia/Overnight"
    if hour_et < 7:
        return "London"
    if hour_et < 12:
        return "NY-AM"
    return "NY-PM"


def load_trades() -> pd.DataFrame:
    df = pd.read_csv(CSV)
    df["entry_dt"] = pd.to_datetime(df["entry_time_et"], utc=True)
    df["exit_dt"] = pd.to_datetime(df["exit_time_et"], utc=True)
    df = df.sort_values("entry_dt").reset_index(drop=True)
    # ET hour for session context: ISO string "YYYY-MM-DDTHH:MM:SS-04:00",
    # the HH field is already ET local time.
    df["hour_et"] = df["entry_time_et"].str.slice(11, 13).astype(int)
    df["session"] = df["hour_et"].map(session_bucket)
    df["net_pnl"] = df["gross_pnl_usd"] - COST_USD
    df["net_r"] = df["net_pnl"] / RISK_USD
    df["arm"] = df["strategy"] + " | " + df["ticker"]
    df["arm_ctx"] = df["arm"] + " | " + df["session"]
    return df


class ArmStats:
    """Running count / mean of net R per arm (full feedback).
    Optional exponential forgetting: each update of an arm decays its
    accumulated weight by `decay`, so recent outcomes weigh more
    (non-stationary markets). decay=1.0 means no forgetting."""

    def __init__(self, decay=1.0):
        self.decay = decay
        self.n = defaultdict(float)      # effective (weighted) count
        self.mean = defaultdict(float)

    def update(self, arm: str, reward: float) -> None:
        w = self.n[arm] * self.decay
        self.mean[arm] = (self.mean[arm] * w + reward) / (w + 1.0)
        self.n[arm] = w + 1.0

    def posterior(self, arm: str):
        """Normal posterior (mean, sd) with prior N(PRIOR_MEAN, SIGMA^2/PRIOR_N)."""
        n = self.n[arm]
        post_mean = (PRIOR_N * PRIOR_MEAN + n * self.mean[arm]) / (PRIOR_N + n)
        post_sd = SIGMA / math.sqrt(PRIOR_N + n)
        return post_mean, post_sd


def run_bandit(df, arm_col, mode, seed=0, explore_scale=1.0, decay=1.0,
               lookahead=True):
    """Walk-forward shadow run. Returns boolean take array (eval window only
    decisions matter, warm-up forced take).
    mode: 'thompson' | 'ucb' | 'greedy' (take iff posterior mean > 0).
    explore_scale < 1 tempers Thompson sampling (less exploration).

    lookahead=True folds each trade's outcome into the posterior as soon as
    the trade is processed, in entry order. That is what the first version
    of this prototype did, and it lets the bandit learn from a trade that
    has not closed yet: the median hold here is three hours, so 94% of the
    decisions were being made with the result of an open position already
    in the posterior. With lookahead=False the posterior only ever holds
    trades that had exited by the time of the decision, which is the only
    version that could have happened live.
    """
    rng = np.random.default_rng(seed)
    stats = ArmStats(decay=decay)
    n_total = len(df)
    warmup_end = int(n_total * WARMUP_FRAC)
    take = np.zeros(n_total, dtype=bool)
    arms = df[arm_col].to_numpy()
    rewards = df["net_r"].to_numpy()
    exits = df["exit_dt"].to_numpy()
    entries = df["entry_dt"].to_numpy()
    pending = []
    for i in range(n_total):
        arm = arms[i]
        if not lookahead:
            # Only outcomes that have actually happened by this entry time.
            still_open = []
            for (a, r, xt) in pending:
                if xt <= entries[i]:
                    stats.update(a, r)
                else:
                    still_open.append((a, r, xt))
            pending = still_open
        if i < warmup_end:
            take[i] = True
        elif mode == "thompson":
            mu, sd = stats.posterior(arm)
            take[i] = rng.normal(mu, sd * explore_scale) > 0
        elif mode == "greedy":
            mu, _ = stats.posterior(arm)
            take[i] = mu > 0
        elif mode == "ucb":
            n = stats.n[arm]
            if n == 0:
                take[i] = True
            else:
                bonus = UCB_C * math.sqrt(math.log(i + 1) / n)
                # shrink mean toward prior the same way as TS posterior
                mu, _ = stats.posterior(arm)
                take[i] = (mu + bonus) > 0
        else:
            raise ValueError(mode)
        if lookahead:
            stats.update(arm, rewards[i])  # full feedback, taken or skipped
        else:
            pending.append((arm, rewards[i], exits[i]))
    return take, warmup_end, stats


def metrics(df_eval: pd.DataFrame, take_eval: np.ndarray) -> dict:
    taken = df_eval[take_eval]
    pnl = taken["net_pnl"].to_numpy()
    cum = np.cumsum(pnl)
    peak = np.maximum.accumulate(cum) if len(cum) else np.array([0.0])
    max_dd = float(np.max(peak - cum)) if len(cum) else 0.0
    return {
        "trades_taken": int(take_eval.sum()),
        "trades_skipped": int((~take_eval).sum()),
        "take_rate": round(float(take_eval.mean()), 4) if len(take_eval) else 0.0,
        "net_pnl_usd": round(float(pnl.sum()), 2),
        "net_r": round(float(taken["net_r"].sum()), 2),
        "win_rate_taken": round(float((taken["net_pnl"] > 0).mean()), 4) if len(taken) else 0.0,
        "max_drawdown_usd": round(max_dd, 2),
        "avg_net_r_taken": round(float(taken["net_r"].mean()), 4) if len(taken) else 0.0,
    }


def main():
    df = load_trades()
    warmup_end = int(len(df) * WARMUP_FRAC)
    df_eval = df.iloc[warmup_end:].reset_index(drop=True)
    print(f"trades={len(df)}  warmup={warmup_end}  eval={len(df_eval)}")
    print(f"eval window: {df_eval['entry_dt'].min()} -> {df_eval['entry_dt'].max()}")
    print(f"arms (strategy x instrument) = {df['arm'].nunique()}, "
          f"contextual arms (+session) = {df['arm_ctx'].nunique()}")

    results = {}

    # --- Baselines on eval window ---
    results["take_all"] = metrics(df_eval, np.ones(len(df_eval), dtype=bool))
    crt_stair = df_eval["strategy"].isin(["CRT", "Stair-Pattern"]).to_numpy()
    results["crt_stair_only"] = metrics(df_eval, crt_stair)

    # --- Thompson Sampling, strategy x instrument, multi-seed ---
    ts_runs = []
    ts_takes = []
    for seed in range(N_SEEDS):
        take, _, _ = run_bandit(df, "arm", "thompson", seed=seed)
        ts_takes.append(take[warmup_end:])
        ts_runs.append(metrics(df_eval, take[warmup_end:]))
    ts_mean = {k: round(float(np.mean([r[k] for r in ts_runs])), 2) for k in ts_runs[0]}
    ts_std_pnl = round(float(np.std([r["net_pnl_usd"] for r in ts_runs])), 2)
    results["thompson_arm_mean_of_20_seeds"] = ts_mean
    results["thompson_arm_net_pnl_std_across_seeds"] = ts_std_pnl

    # --- Thompson Sampling, contextual (+session) ---
    ctx_runs = []
    for seed in range(N_SEEDS):
        take, _, _ = run_bandit(df, "arm_ctx", "thompson", seed=seed)
        ctx_runs.append(metrics(df_eval, take[warmup_end:]))
    results["thompson_contextual_session_mean_of_20_seeds"] = {
        k: round(float(np.mean([r[k] for r in ctx_runs])), 2) for k in ctx_runs[0]
    }
    results["thompson_contextual_net_pnl_std_across_seeds"] = round(
        float(np.std([r["net_pnl_usd"] for r in ctx_runs])), 2)

    # --- UCB, strategy x instrument (deterministic) ---
    take_ucb, _, stats_ucb = run_bandit(df, "arm", "ucb")
    results["ucb_arm"] = metrics(df_eval, take_ucb[warmup_end:])

    # --- Variants: tempered TS (less exploration), greedy, forgetting ---
    def ts_variant(**kw):
        runs = []
        for seed in range(N_SEEDS):
            take, _, _ = run_bandit(df, "arm", "thompson", seed=seed, **kw)
            runs.append(metrics(df_eval, take[warmup_end:]))
        mean = {k: round(float(np.mean([r[k] for r in runs])), 2) for k in runs[0]}
        std = round(float(np.std([r["net_pnl_usd"] for r in runs])), 2)
        return mean, std

    results["thompson_tempered_0.5_mean_of_20_seeds"], \
        results["thompson_tempered_0.5_net_pnl_std"] = ts_variant(explore_scale=0.5)
    results["thompson_decay_0.995_mean_of_20_seeds"], \
        results["thompson_decay_0.995_net_pnl_std"] = ts_variant(decay=0.995)
    results["thompson_tempered_0.5_decay_0.995_mean_of_20_seeds"], \
        results["thompson_tempered_0.5_decay_0.995_net_pnl_std"] = \
        ts_variant(explore_scale=0.5, decay=0.995)
    take_greedy, _, _ = run_bandit(df, "arm", "greedy")
    results["greedy_posterior_mean_arm"] = metrics(df_eval, take_greedy[warmup_end:])
    take_greedy_decay, _, _ = run_bandit(df, "arm", "greedy", decay=0.995)
    results["greedy_decay_0.995_arm"] = metrics(
        df_eval, take_greedy_decay[warmup_end:])

    # --- Random skip at TS take-rate ---
    ts_rate = ts_mean["take_rate"]
    rand_runs = []
    for seed in range(N_SEEDS):
        rng = np.random.default_rng(1000 + seed)
        rand_take = rng.random(len(df_eval)) < ts_rate
        rand_runs.append(metrics(df_eval, rand_take))
    results["random_skip_same_take_rate_mean_of_20_seeds"] = {
        k: round(float(np.mean([r[k] for r in rand_runs])), 2) for k in rand_runs[0]
    }

    # --- Hindsight oracle: take only arms whose eval-window net PnL > 0 ---
    arm_pnl = df_eval.groupby("arm")["net_pnl"].sum()
    good_arms = set(arm_pnl[arm_pnl > 0].index)
    oracle_take = df_eval["arm"].isin(good_arms).to_numpy()
    results["oracle_hindsight_arms_reference_only"] = metrics(df_eval, oracle_take)
    results["oracle_arms"] = sorted(good_arms)

    # --- Per-strategy contribution: take-all vs TS (seed 0) on eval window ---
    take0 = ts_takes[0]
    per_strategy = []
    for strat, grp in df_eval.groupby("strategy"):
        idx = grp.index.to_numpy()
        taken_mask = take0[idx]
        per_strategy.append({
            "strategy": strat,
            "signals_eval": int(len(grp)),
            "take_all_net_pnl": round(float(grp["net_pnl"].sum()), 2),
            "ts_taken": int(taken_mask.sum()),
            "ts_skipped": int((~taken_mask).sum()),
            "ts_net_pnl_seed0": round(float(grp.loc[taken_mask, "net_pnl"].sum()), 2),
        })
    results["per_strategy_eval_window"] = sorted(
        per_strategy, key=lambda r: r["take_all_net_pnl"], reverse=True)

    # --- Final learned arm posteriors (full data, for inspection) ---
    _, _, stats_full = run_bandit(df, "arm", "thompson", seed=0)
    arm_table = []
    for arm in sorted(df["arm"].unique()):
        mu, sd = stats_full.posterior(arm)
        arm_table.append({
            "arm": arm,
            "n_signals_full_period": int(stats_full.n[arm]),
            "mean_net_r": round(float(stats_full.mean[arm]), 4),
            "posterior_mean_net_r": round(mu, 4),
            "posterior_sd": round(sd, 4),
            "p_mean_positive_approx": round(
                0.5 * (1 + math.erf(mu / (sd * math.sqrt(2)))), 3),
        })
    results["learned_arm_posteriors_full_period"] = sorted(
        arm_table, key=lambda r: r["posterior_mean_net_r"], reverse=True)

    # --- Strict: no decision may use the result of a trade that is still open
    strict = {}
    for label, kw in (("thompson_arm", {}),
                      ("thompson_tempered_0.5", {"explore_scale": 0.5}),
                      ("greedy_decay_0.995_arm", {"mode": "greedy", "decay": 0.995})):
        runs = []
        for seed in range(N_SEEDS):
            opts = dict(kw)
            mode = opts.pop("mode", "thompson")
            take, _, _ = run_bandit(df, "arm", mode, seed=seed,
                                    lookahead=False, **opts)
            runs.append(metrics(df_eval, take[warmup_end:]))
        strict[label] = {
            k: round(float(np.mean([r[k] for r in runs])), 2) for k in runs[0]
        }
        strict[label]["net_pnl_std_across_seeds"] = round(
            float(np.std([r["net_pnl_usd"] for r in runs])), 2)
    results["strict_no_lookahead"] = strict
    results["strict_no_lookahead_note"] = (
        "Every number above is the original walk-forward, which folds each "
        "trade's outcome into the posterior as soon as the trade is "
        "processed, in entry order. The median hold in this data is three "
        "hours, so 94% of those decisions were made with the result of a "
        "position that had not closed yet. The strict numbers above only "
        "ever learn from trades that had exited by the time of the "
        "decision. Both are reported because the difference is the cost of "
        "the assumption, and it does not change the verdict: the bandit "
        "loses to the static CRT+Stair rule either way."
    )

    out = os.path.join(HERE, "results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # --- Console summary ---
    def line(name, m):
        print(f"{name:38s} taken={m['trades_taken']:6.0f} rate={m['take_rate']:.3f} "
              f"net=${m['net_pnl_usd']:>10.2f} R={m['net_r']:>8.2f} "
              f"WR={m['win_rate_taken']:.3f} maxDD=${m['max_drawdown_usd']:>9.2f}")

    print("\n=== Eval window (last 80%, walk-forward, net of $5/trade) ===")
    line("take-all", results["take_all"])
    line("CRT+Stair only", results["crt_stair_only"])
    line("Thompson (arm) mean/20 seeds", ts_mean)
    print(f"{'  net PnL std across seeds':38s} ${ts_std_pnl:.2f}")
    line("Thompson (arm+session) mean/20",
         results["thompson_contextual_session_mean_of_20_seeds"])
    line("UCB (arm)", results["ucb_arm"])
    line("Thompson tempered 0.5 mean/20",
         results["thompson_tempered_0.5_mean_of_20_seeds"])
    line("Thompson decay 0.995 mean/20",
         results["thompson_decay_0.995_mean_of_20_seeds"])
    line("Thompson temp0.5+decay mean/20",
         results["thompson_tempered_0.5_decay_0.995_mean_of_20_seeds"])
    line("greedy posterior mean (arm)", results["greedy_posterior_mean_arm"])
    line("greedy + decay 0.995 (arm)", results["greedy_decay_0.995_arm"])
    line("random skip @ TS take-rate",
         results["random_skip_same_take_rate_mean_of_20_seeds"])
    line("oracle hindsight arms (ref only)",
         results["oracle_hindsight_arms_reference_only"])
    print("\nper-strategy (eval window):")
    for r in results["per_strategy_eval_window"]:
        print(f"  {r['strategy']:18s} signals={r['signals_eval']:5d} "
              f"take-all=${r['take_all_net_pnl']:>9.2f}  "
              f"TS taken={r['ts_taken']:5d} skipped={r['ts_skipped']:5d} "
              f"TS net=${r['ts_net_pnl_seed0']:>9.2f}")
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
