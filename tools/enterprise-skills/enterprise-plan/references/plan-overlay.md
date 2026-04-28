# Plan Overlay

Add these fields to the normal implementation plan:

- `Proof Scope Target`
- `Contract Path`
- `Risky Dependencies`
- `Required Review Boundary`
- `Drift Stop Rule`
- `File And Module Architecture`
- `E2E Trace And Edge Cases`
- `Repo Gate Matrix`
- `Live Proof Artifact Plan`

For each task, include:

- exact files
- file responsibility, directory rationale, public seam, and SRP risk
- postconditions or deliverables covered
- test command
- expected `RED` signal
- expected `GREEN` signal
- live DB command for schema/query work
- headless browser command for UI, PDF upload, file upload, preview/download, modal, navigation, or rendered-output work
- local command that mirrors each required CI/PR gate affected by the task
- live-proof artifact path or script when runtime DB/integration behavior is claimed
- edge cases covered or explicitly scoped out

The build phase should be able to execute from the plan without guessing.

If the repo gate matrix is incomplete, the plan is not ready. Unknown PR body
requirements, no-new-mock gates, DB ownership gates, live-proof registry checks,
or browser/PDF commands are planning failures, not acceptable CI discoveries.
