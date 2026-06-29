# Postmortem: 1h burn rate 3.5x exceeds threshold (budget 4.2% remaining)

**Date:** 2026-06-27  
**Severity:** critical  
**Service:** demo-api  
**Incident ID:** INC-005  

## Summary

Active alert detected — create incident and run suggested runbook.

## Timeline

- **2026-06-27T17:04:21** `watch_tick` ops_watch 
- **2026-06-27T17:04:21** `watch_tick` ops_watch 
- **2026-06-27T17:04:31** `workflow_start` log_scan 
- **2026-06-27T17:04:31** `observe` log_scan observe
- **2026-06-27T17:04:31** `decide` log_scan decide — outcome=errors_found
- **2026-06-27T17:04:31** `suggest` log_scan act
- **2026-06-27T17:04:31** `verify` log_scan verify — exit 0 (expected 0)
- **2026-06-27T17:04:31** `workflow_end` log_scan 
- **2026-06-27T17:04:32** `watch_tick` ops_watch 
- **2026-06-27T17:04:33** `watch_tick` ops_watch 
- **2026-06-27T17:04:38** `workflow_start` health_check 
- **2026-06-27T17:04:38** `observe` health_check observe
- **2026-06-27T17:04:38** `decide` health_check decide — outcome=unhealthy
- **2026-06-27T17:04:38** `act` health_check act — Demo fix: run `python -m are sre demo-server` in another ter
- **2026-06-27T17:04:38** `verify` health_check verify — optional check skipped: <urlopen error [Errno 61] Connection
- **2026-06-27T17:04:38** `workflow_end` health_check 
- **2026-06-27T17:04:38** `workflow_start` incident_triage 
- **2026-06-27T17:04:38** `observe` incident_triage observe
- **2026-06-27T17:04:38** `observe` incident_triage observe
- **2026-06-27T17:04:38** `observe` incident_triage observe
- **2026-06-27T17:04:38** `decide` incident_triage decide — outcome=alert_fired
- **2026-06-27T17:04:38** `act` incident_triage act
- **2026-06-27T17:04:38** `act` incident_triage act
- **2026-06-27T17:04:38** `act` incident_triage act — Post to #incidents: investigating alert, runbook slo_burn.
- **2026-06-27T17:04:38** `verify` incident_triage verify — exit 0 (expected 0)
- **2026-06-27T17:04:38** `workflow_end` incident_triage 
- **2026-06-27T17:04:38** `workflow_start` deploy_verify 
- **2026-06-27T17:04:38** `observe` deploy_verify observe
- **2026-06-27T17:04:38** `decide` deploy_verify decide — outcome=deploy_ready
- **2026-06-27T17:04:38** `act` deploy_verify act
- **2026-06-27T17:04:38** `act` deploy_verify act — Promote only if smoke tests pass and error rate is stable.
- **2026-06-27T17:04:38** `verify` deploy_verify verify — exit 0 (expected 0)
- **2026-06-27T17:04:38** `verify` deploy_verify verify — pytest passed
- **2026-06-27T17:04:38** `verify` deploy_verify verify — optional check skipped: <urlopen error [Errno 61] Connection
- **2026-06-27T17:04:38** `workflow_end` deploy_verify 
- **2026-06-27T17:04:38** `workflow_start` postmortem_draft 
- **2026-06-27T17:04:38** `observe` postmortem_draft observe
- **2026-06-27T17:04:38** `observe` postmortem_draft observe
- **2026-06-27T17:04:38** `decide` postmortem_draft decide — outcome=has_history
- **2026-06-27T17:04:38** `act` postmortem_draft act
- **2026-06-27T17:04:38** `act` postmortem_draft act — Postmortem saved to data/postmortems/.
Review: Summary, Time
- **2026-06-27T17:04:38** `verify` postmortem_draft verify — exit 0 (expected 0)
- **2026-06-27T17:04:38** `workflow_end` postmortem_draft 
- **2026-06-27T17:04:39** `watch_tick` ops_watch 
- **2026-06-27T17:13:33** `workflow_start` log_scan 
- **2026-06-27T17:13:33** `observe` log_scan observe
- **2026-06-27T17:13:33** `decide` log_scan decide — outcome=errors_found
- **2026-06-27T17:13:33** `suggest` log_scan act
- **2026-06-27T17:13:33** `verify` log_scan verify — exit 0 (expected 0)
- **2026-06-27T17:13:33** `workflow_end` log_scan 

## Root Cause

_(5-whys analysis — fill in during review)_

1. What happened?
2. Why did it happen?
3. Why was it not caught earlier?

## Action Items

| Owner | Action | Due |
|-------|--------|-----|
| platform-team | Add runbook step for recurrence | TBD |
| platform-team | Improve alert threshold tuning | TBD |

## Lessons Learned

- Audit log captured workflow steps for replay.
- Autonomy gates prevented unapproved destructive actions.
