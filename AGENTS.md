# Time Tracking

## Project rules

- Preserve `PRIVACY.md`, MV3 manifest, existing CI/release and store packaging. Keep all assignment/person identifiers, work-place/event-type codes, HA tokens, URLs and real attendance data out of source, fixtures and evidence.
- Use synthetic times, tenant-neutral values and mocked browser/storage/API transports. Do not book, rewrite or delete SAP SuccessFactors attendance/time records, query real HA history, use browser sessions, access tenant data or change permissions without separate explicit approval.
- No main push, release, version bump, store upload or deployment without separate authorization; the existing main workflow can release automatically.


## Agentic development (additive, development tooling only)

Read [framework methodology](.github/copilot-instructions.md), the
[shared ADF skill](.agents/skills/adf/SKILL.md) and
[project guide](docs/AGENTIC-DEVELOPMENT.md) before implementation.
Use the pinned native runner when the existing session and approved gates
support it, otherwise record the missing native check. The framework is
optional and never grants permissions. Keep existing product and security
rules intact; no remote writes, publication or deployment without explicit
separate owner approval.

## Dependabot updates (owner-approved, 2026-12-30)

The owner authorized unattended merges of Dependabot pull requests. This is the
only exception to the merge approval rules in this file, and such a merge needs
no developer prerelease. All of these conditions must hold:

- `dependabot[bot]` opened the pull request, and its branch holds only
  Dependabot's commits and merges of the default branch.
- It is a patch or minor update. Judge an image digest by the version behind it.
- Every check on the current head finished without a failure, and at least one
  successful check exercises the changed files. A skipped check proves nothing.
- The old version is not pinned on purpose, for example by a recorded
  measurement, a test or a documented runtime version.
- The merge cannot publish a release or start a deployment.

Merge exactly the checked head commit. Anything else, and every major update,
goes to the owner with a recommendation. Releases and deployments always keep
their separate approval.
