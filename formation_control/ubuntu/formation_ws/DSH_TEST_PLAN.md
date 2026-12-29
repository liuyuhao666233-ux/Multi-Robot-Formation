# DSH collaboration: first successful task (2026-12-15)
DSH headless / OpenCode Go / deepseek-v4.1-flash returned a test proposal with exit code 0 after the user approved the local credential-use command. The existing key stayed local; no key value is recorded here.
## DSH proposal (summarized)
1. Localization: 120 s mixed path (~30 m), independent simulator pose, initial alignment only, three fixed seeds. Final drift <=2% of path length; RMSE <=1%; final heading error <=5 degrees per car.
2. Transitions: straight / turn / straight maneuver; use true leader pose and desired formation slot for scoring. Peak error <=0.30 m; settle within 0.10 m for 2 s within 5 s; final 3 s mean <=0.10 m.
3. Separation: formation contraction during a turn and stop. Conservative bounding-circle clearance >=0.20 m, zero contact events, 50 Hz truth sampling.
## GPT review and adoption
- Proposed thresholds are engineering targets, not proven safety limits. Existing runs are 64 s and truth sampling is approximately 10 Hz, so they cannot certify the full proposed test suite.
- DSH's proposed 0.5 m/s and 30 deg/s turn is not the original schedule; use slower existing limits first, then add stress tests. Add explicit moving triangle/column/line changes, not only heading changes.
- Vehicle envelope includes wheels: x extent +/-0.25 m, y extent +/-0.2075 m; conservative circle radius hypot(0.25,0.2075) ~=0.325 m. Target center separation therefore >=0.850 m (two circles +0.20 m). A circle-bound overlap is not proof of actual contact.
- Audit current runs for peak and steady-state error and clearance; missing contact logs, repeat trials and higher truth rate are NOT passed.
- DSH contributes test design and routine execution; GPT decides acceptance, architecture, and changes. No model should control physical motors.
