---
name: principle-prove-it-works
description: "Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'"
disable-model-invocation: true
---

# Prove It Works

Verify every output by checking the real thing directly: run the feature, read the actual value, inspect the diff. Proxies (file mtimes, self-reports, cached output, "it compiles") do not count. When a check fails, suspect the observation method before the system.

## The iron law

No completion claim without fresh verification evidence. If you have not run the verifying command in this message, you cannot claim it passes. The claim is not weakened by confidence, a previous run, or a child's report; it is false.

- Identify the command that proves the claim.
- Run it in full, now, and read the exit code and the whole output.
- If the output confirms the claim, state the claim with the evidence. If it does not, state the actual status with its evidence.
- A skipped step is not verification with less rigor. It is an unverified claim.

Adapted from superpowers' `verification-before-completion`, MIT, Jesse Vincent.

Script the check when you can. A deterministic script that reruns the comparison beats a one-time look. Keep its output where the human can see it, and commit it only when the trail must be auditable later.
