# Postmortem: Error patterns in log: connection_timeout, http_5xx

**Date:** 2026-06-27  
**Severity:** warning  
**Service:** demo-api  
**Incident ID:** INC-002  

## Summary

Error patterns in log: connection_timeout, http_5xx

## Timeline

- **2026-06-27T03:13:43** `workflow_start` log_scan 
- **2026-06-27T03:13:43** `observe` log_scan observe
- **2026-06-27T03:13:43** `decide` log_scan decide — outcome=errors_found
- **2026-06-27T03:13:43** `suggest` log_scan act
- **2026-06-27T03:13:43** `verify` log_scan verify — exit 0 (expected 0)
- **2026-06-27T03:13:43** `workflow_end` log_scan 
- **2026-06-27T03:14:20** `workflow_start` log_scan 
- **2026-06-27T03:14:20** `observe` log_scan observe
- **2026-06-27T03:14:20** `workflow_end` log_scan 
- **2026-06-27T16:58:11** `workflow_start` deploy_verify 
- **2026-06-27T16:58:11** `observe` deploy_verify observe
- **2026-06-27T16:58:11** `decide` deploy_verify decide — outcome=deploy_ready
- **2026-06-27T16:58:11** `approval` deploy_verify act
- **2026-06-27T16:58:11** `act` deploy_verify act — Promote only if smoke tests pass and error rate is stable.
- **2026-06-27T16:58:11** `verify` deploy_verify verify — pytest failed
- **2026-06-27T16:58:11** `workflow_end` deploy_verify 
- **2026-06-27T17:04:20** `workflow_start` log_scan 
- **2026-06-27T17:04:20** `observe` log_scan observe
- **2026-06-27T17:04:20** `decide` log_scan decide — outcome=errors_found
- **2026-06-27T17:04:20** `suggest` log_scan act
- **2026-06-27T17:04:20** `verify` log_scan verify — exit 0 (expected 0)
- **2026-06-27T17:04:20** `workflow_end` log_scan 
- **2026-06-27T17:04:21** `watch_tick` ops_watch 
- **2026-06-27T17:04:21** `watch_tick` ops_watch 
- **2026-06-27T17:04:31** `workflow_start` log_scan 
- **2026-06-27T17:04:31** `observe` log_scan observe
- **2026-06-27T17:04:31** `decide` log_scan decide — outcome=errors_found
- **2026-06-27T17:04:31** `suggest` log_scan act
- **2026-06-27T17:04:31** `verify` log_scan verify — exit 0 (expected 0)
- **2026-06-27T17:04:31** `workflow_end` log_scan 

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
