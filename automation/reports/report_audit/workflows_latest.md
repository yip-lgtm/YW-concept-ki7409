# Report audit - workflow completeness

Whether every step of the pipeline could still happen.

**1 red** - 2 amber - 98 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Red - does not add up

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| workflow_steps | unified-pipeline.yml -> automation/rl_bandit_shadow/live/intents_ttrades.jsonl | committed path exists | the path to exist | missing |

- **unified-pipeline.yml -> automation/rl_bandit_shadow/live/intents_ttrades.jsonl** - this commit step publishes nothing, so the report it feeds stops being written

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| workflow_steps | daily-watchdog.yml | timeout declared | a timeout | none |
| workflow_steps | pipeline-watchdog.yml | timeout declared | a timeout | none |

- **daily-watchdog.yml** - a workflow with no timeout can hold a runner for the default six hours
- **pipeline-watchdog.yml** - a workflow with no timeout can hold a runner for the default six hours

## Verified

- arena.yml -> scripts/arena.py: script compiles
- arena.yml -> scripts/arena_report.py: script compiles
- bandit-shadow.yml -> scripts/test_live_shadow.py: script compiles
- bandit-shadow.yml -> scripts/bandit_shadow_update.py: script compiles
- daily-auto-push.yml -> scripts/daily_auto_push.py: script compiles
- daily-settlement-llm-opt.yml -> automation/scripts/daily_settlement_llm_opt.py: script compiles
- fetch-deep-history.yml -> scripts/fetch_deep_history.py: script compiles
- fetch-futures-history.yml -> scripts/fetch_yahoo_history.py: script compiles
- live-scan.yml -> scripts/live_scan.py: script compiles
- live-scan.yml -> scripts/live_scan_tracker.py: script compiles
- llm-iteration-scientist.yml -> automation/scripts/llm_iteration_scientist.py: script compiles
- ocs-btc-5m.yml -> scripts/ocs_act.py: script compiles
- ocs-btc-5m.yml -> scripts/ocs_position_tracker.py: script compiles
- ocs-btc-5m.yml -> scripts/ocs_daily_report.py: script compiles
- per-agent-iteration.yml -> scripts/llm_iterate_all.py: script compiles
- report-audit.yml -> scripts/test_report_audit.py: script compiles
- report-audit.yml -> scripts/audit_report_metrics.py: script compiles
- report-audit.yml -> scripts/audit_workflow_steps.py: script compiles
- report-audit.yml -> scripts/audit_strategy_fidelity.py: script compiles
- strategy-ranking.yml -> scripts/clean_state_files.py: script compiles
- strategy-ranking.yml -> scripts/strategy_ranking.py: script compiles
- strategy-ranking.yml -> scripts/daily_settlement.py: script compiles
- strategy-ranking.yml -> scripts/settlement_llm_intervene.py: script compiles
- strategy-ranking.yml -> scripts/rl_iterate.py: script compiles
- strategy-ranking.yml -> scripts/rl_arm_report.py: script compiles
- strategy-ranking.yml -> scripts/llm_iterate_all.py: script compiles
- strategy-ranking.yml -> scripts/historical_backtest.py: script compiles
- strategy-ranking.yml -> automation/scripts/weight_optimizer.py: script compiles
- strategy-ranking.yml -> scripts/param_optimizer.py: script compiles
- strategy-ranking.yml -> scripts/llm_iterate.py: script compiles
- strategy-ranking.yml -> scripts/strategy_tg_summary.py: script compiles
- strategy-ranking.yml -> scripts/update_dashboard_data.py: script compiles
- strategy-ranking.yml -> scripts/regen_review_manifests.py: script compiles
- strategy-ranking.yml -> scripts/daily_auto_push.py: script compiles
- strategy-reward.yml -> scripts/strategy_reward.py: script compiles
- supervisor-monitor.yml -> scripts/supervisor_monitor.py: script compiles
- supervisor-monitor.yml -> scripts/strategy_supervisor.py: script compiles
- sys-engineer.yml -> automation/scripts/sys_engineer.py: script compiles
- tg-backfill.yml -> automation/scripts/tg_backfill.py: script compiles
- unified-pipeline.yml -> scripts/clean_state_files.py: script compiles
- unified-pipeline.yml -> scripts/live_scan.py: script compiles
- unified-pipeline.yml -> scripts/live_scan_tracker.py: script compiles
- unified-pipeline.yml -> scripts/strategy_supervisor.py: script compiles
- unified-pipeline.yml -> scripts/sys_engineer.py: script compiles
- unified-pipeline.yml -> scripts/tech_analyst.py: script compiles
- unified-pipeline.yml -> scripts/ttrades_btc.py: script compiles
- unified-pipeline.yml -> scripts/ttrades_l_strategies.py: script compiles
- unified-pipeline.yml -> scripts/ttrades_tracker.py: script compiles
- unified-pipeline.yml -> scripts/update_dashboard_data.py: script compiles
- unified-pipeline.yml -> scripts/regen_review_manifests.py: script compiles
- update-dashboard-data.yml -> scripts/update_dashboard_data.py: script compiles
- weekly-readme.yml -> scripts/weekly_readme_update.py: script compiles
- yw-publish-signal.yml -> scripts/publish_signal.py: script compiles
- arena.yml -> automation/reports/arena/: committed path exists
- bandit-shadow.yml -> automation/rl_bandit_shadow/live/outcomes.jsonl: committed path exists
- bandit-shadow.yml -> automation/rl_bandit_shadow/live/state.json: committed path exists
- bandit-shadow.yml -> automation/rl_bandit_shadow/live/report_latest.json: committed path exists
- bandit-shadow.yml -> automation/rl_bandit_shadow/live/report_latest.md: committed path exists
- bandit-shadow.yml -> automation/rl_bandit_shadow/live/apex_accounts.json: committed path exists
- bandit-shadow.yml -> automation/rl_bandit_shadow/live/tg_digest.json: committed path exists
- daily-settlement-llm-opt.yml -> automation/reports/daily_settlement/: committed path exists
- daily-settlement-llm-opt.yml -> automation/state/ops_dd_hold.json: committed path exists
- daily-settlement-llm-opt.yml -> automation/reports/strategy_ranking/iterations/: committed path exists
- daily-settlement-llm-opt.yml -> automation/src/: committed path exists
- fetch-deep-history.yml -> automation/data/deep_history/: committed path exists
- fetch-futures-history.yml -> automation/data/deep_history/: committed path exists
- live-scan.yml -> automation/reports/live_scan/: committed path exists
- live-scan.yml -> automation/rl_bandit_shadow/live/intents.jsonl: committed path exists
- live-scan.yml -> automation/rl_bandit_shadow/live/context_cache.json: committed path exists
- llm-iteration-scientist.yml -> automation/reports/strategy_ranking/iterations/: committed path exists
- llm-iteration-scientist.yml -> automation/src/: committed path exists
- ocs-btc-5m.yml -> automation/reports/ocs_btc_5m/: committed path exists
- per-agent-iteration.yml -> automation/reports/strategy_ranking/iterations/: committed path exists
- report-audit.yml -> automation/reports/report_audit/: committed path exists
- strategy-ranking.yml -> docs/dashboard-data.json: committed path exists
- strategy-ranking.yml -> automation/reports/strategy_ranking/: committed path exists
- strategy-reward.yml -> automation/reports/strategy_ranking/: committed path exists
- supervisor-monitor.yml -> automation/reports/supervisor/: committed path exists
- sys-engineer.yml -> automation/reports/sys_engineer/: committed path exists
- unified-pipeline.yml -> automation/reports/live_scan/: committed path exists
- unified-pipeline.yml -> automation/rl_bandit_shadow/live/intents.jsonl: committed path exists
- unified-pipeline.yml -> automation/rl_bandit_shadow/live/context_cache.json: committed path exists
- unified-pipeline.yml -> automation/reports/ocs_btc_5m/: committed path exists
- unified-pipeline.yml -> automation/reports/supervisor/: committed path exists
- unified-pipeline.yml -> automation/reports/sys_engineer/: committed path exists
- unified-pipeline.yml -> automation/reports/tech_analyst/: committed path exists
- unified-pipeline.yml -> automation/reports/ttrades_btc/: committed path exists
- unified-pipeline.yml -> docs/dashboard-data.json: committed path exists
- update-dashboard-data.yml -> docs/dashboard-data.json: committed path exists
- weekly-readme.yml -> README.md: committed path exists
- yw-publish-signal.yml -> automation/reports/daily/: committed path exists
- closed trades: artifact present
- signals: artifact present
- live heartbeat: artifact present
- 24h board: artifact present
- daily settlement: artifact present
- RL exit A/B: artifact present
- arena banter: banter freshness
