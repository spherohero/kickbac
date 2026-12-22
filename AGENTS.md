# kickBAC engineering guidance

## Current workspace and service status, December 22, 2026

Development moved from danteasus to **homedante**. This section supersedes older
checkout paths, two-Bot setup notes and always-online statements in this repository.

- Working checkout: `D:/nicho/kickbac/repo`. One homedante agent covers both the
  backend and firmware roles. The danteasus worktrees are kept as history; do not
  start new work there.
- `D:/nicho/kickbac/handoff/backend.md` and `handoff/firmware.md` (outside Git)
  hold the recovery order and the closing evidence from each role.
- **Production is offline.** The Vultr VM behind `https://api.kickbac.vodka` was
  destroyed, and its address `144.202.38.243` is no longer ours. "Live" and "deployed" elsewhere describe
  October 18. No off-VM copy of the production database has been found, so do not
  initialize a production database, provision a device or start an empty server on
  that hostname until Nicholas decides how to recover it. Local test databases are fine.
- The last verified XIAO image is `ff0429d` (PR #45). It saved **both** Wi-Fi and the
  `kb-demo-01` device credential on the board. Older RAM-only statements describe
  earlier images. Do not erase, reflash or reprovision that board before recovery.
- `firmware/tools/provision_device.py` still targets the old VM address. Do not run
  it until it points at a replacement server.

## Required Liam / iOS agent synchronization

Before integration work, read `docs/LIAM_BACKEND_HANDOFF.md`, starting with its latest change/branch checkpoint, plus `docs/API.md` and live OpenAPI. This applies to every role, including agents working under `ios/`; nested guidance does not replace the shared contract. Fetch current remote refs first without discarding local edits. An active agent or older branch does not automatically receive new main documentation: read `git show origin/main:docs/LIAM_BACKEND_HANDOFF.md` after fetching if updating the working branch is unsafe. Liam owns integrating main into his active branch; do not switch, reset or rewrite it for him.

Every backend/firmware/shared-contract change, merge or branch cleanup must include a Liam-facing entry in that handoff: owner, branch/head/base, PR/merge SHA and state, current versus proposed behavior, BREAKING/NON-BREAKING, exact client action (or none), endpoint/schema/examples (or explicitly unchanged), verification level/commands and remaining gates. Publish the entry with the work and refresh merge/deployment status afterward. Update canonical contract docs/examples/tests for actual API changes; a room message alone is not a portable handoff. Notify Nicholas before material client changes with `=== LIAM / iOS IMPACT ===`, and also `=== BACKEND CONTRACT CHANGE ===` for firmware-driven changes. Never mark an agent as notified, a client change implemented, or native acceptance passed merely because documentation was published.

## Firmware Bot startup — verified diagnostic foundation

Firmware/ESP32 role: read `docs/FIRMWARE_BOT_STARTUP.md` before substantive work. Creation fields/persona are `docs/bots/firmware/PROFILE.md` and `SOUL.md`; SOUL must be installed into the new Bot's own profile, not assumed active from the repo. Prepared local cwd is `D:/nicho/kickbac/repo`. Backend Bot keeps its separate startup/worktree; a group does not share files, credentials or USB access.

PR #10 (`016d5b8`) and merged-main CI verify the USB/Wi-Fi/device-auth foundation, not sensor/ADC/sampling/uploads. Actual XIAO ESP32-S3 and MQ breakout are confirmed; pressure sensor unavailable, DHT11 unproven. Re-enumerate current hardware; Austin's measured supply/divider sign-off and truthful duration coordination remain gates. No-trigger is no result, not zero; do not fabricate breath duration/BAC. Nicholas authorizes focused branch commits/pushes and reviewed/tested ready merges. Preserve peer work and role-specific guidance; this startup supersedes historical unstarted-firmware/public-timeout/no-push notes, not safety or collaboration gates. Orientation alone is not a request to flash, wire, deploy or rewrite the backend/iOS app.

## Hermes Bots startup and current client status

Nicholas is separating backend/webserver and ESP32 responsibilities into collaborating Hermes Bots. Backend Bot creation fields are in `docs/bots/backend/PROFILE.md`, the profile-scoped SOUL template is `docs/bots/backend/SOUL.md`, and the full current handoff is `docs/bots/backend/START_HERE.md`; read that handoff before backend work. Repository SOUL templates are not automatically loaded by Hermes. Each Bot needs its own profile, explicit working directory and isolated worktree; a group does not synchronize files, credentials or tools. The backend Bot's intended local worktree is `D:/nicho/kickbac/repo`; do not start it in the dirty historical checkout. Other roles retain their own handoffs and ownership.

Backend/API/TLS/profile/history/games and backend CI are delivered, not pending initial setup. Read current Git/live OpenAPI and `docs/BACKEND_RELEASE_VERIFICATION.md` before relying on snapshots. `docs/bots/backend/IOS_REVIEW.md` is a historical source review of `2cc42da6`, not a verdict on Liam's newer branch. The latest handoff records newer published client work and verification limits; refresh his tip before assigning work or judging merge readiness. Actual native acceptance remains Liam-owned; do not treat CI/source or an owner report as independently reproduced iPhone acceptance, or take over his app.

Use concise actionable group messages with owner, current/proposed contract, branch/commit, evidence level and required acknowledgment. Inform Nicholas of Liam impact before material changes; agreement between Bots does not replace the collaboration gate. Do not put secrets in the group, edit another Bot's profile/worktree, or create acknowledgment loops/unrequested routines. Readback of external effects is required before claiming success. Startup orientation alone does not request implementation or deployment.

Read `docs/PROJECT_BRIEF.md` before substantive work; it is the full user-authored engineering brief. Display name is **kickBAC**. Nicholas owns backend/infrastructure FIRST, then ESP32 firmware; Liam owns SwiftUI. Do not rewrite, redesign, reorganize or overwrite his app. Assume concurrent work.

## Latest client ownership superseding temporary takeover

Nicholas has returned all remaining iOS work/control to Liam. Backend stopped its
isolated client worker; PR32 stays draft/unmerged and the original Liam ref is
preserved. Read `docs/LIAM_BACKEND_HANDOFF.md` for exact clean local/published heads
and unresolved SPEC findings. The earlier04:00 extension is historical, not
continued permission for backend to edit/push/merge the app. Backend/API/hosting
and firmware-owner coordination continue within their existing ownership.

## Current release checkpoint superseding older delivery counts

Existing authorized production is **schema 8 / 38 operations**, immutable
`4a29218`, PR #43 merge `d92a640`, activated 2026-10-18T10:53:55 UTC. Atomic
device-party resolve/current-party policy (PR #40) and private App reading
save/history/summary are live. Read `docs/FINAL_BACKEND_HANDOFF.md`,
`docs/BACKEND_RELEASE_VERIFICATION.md` and `docs/LIAM_BACKEND_HANDOFF.md` first.
Parent 641 tests, target 70, independent SPEC/QUALITY, exact PR/main CI,
retained backups/private 7→8 preservation/final migration/public readback passed.
Original device demo persists exactly once; fresh heartbeat read back 10:56:36 UTC.
Saved-Wi-Fi firmware PR #41 is merged; Wi-Fi reset restore is separate from
RAM-only device-bearer bootstrap. No remote start or calibrated BAC implemented.
Older schema/count/offline/temporary-iOS-permission statements are historical;
Liam owns all app work and native acceptance. No provider setup is reopened.

## Current delivery scope

Nicholas explicitly authorized full GitHub control for this kickBAC project: focused commits, branch publication, reviewed PRs and tested merges. This supersedes older no-push/no-merge checkpoints, not protection of teammate work/secrets or the prohibition on force-push/history rewrites/destructive resets/branch deletion. Keep unfinished firmware/client work off main.

Backend profile, phone Action source, deployment artifacts, JWKS cache hardening and generic games are published/merged. Current games release exposes17 operations and requires explicit schema4 migration; inspect current live OpenAPI and `docs/BACKEND_RELEASE_VERIFICATION.md`, not older schema2/3-only notes. Phone stays Auth0-owned; name/photo use private `/v1/me/profile`. Per-person test history already persists by the same verified subject at `/v1/measurements`, independent of profile creation/edits; unavailable BAC is null, not zero. Generic game results/stats use an immutable private ledger and10 participation points per completion, never BAC/drinking/test rewards. Client-reported games are not verified competitive scoring, a party engine or a public leaderboard.

Use `docs/LIAM_BACKEND_HANDOFF.md` for client catch-up. Liam owns real native login/access-token/profile/history/game acceptance; delegation does not mean those tests passed. Auth0 SMS/grant and separate feedback deployment/binding are configured; do not repeat Twilio approval/funding/setup from stale notes. GitHub workflow permission is verified and the pinned backend workflow is merged through PR #11. Branch, PR and merged-main backend runs passed: Python3.11/3.12 tests/lint/format/compile/simulator and Node22 Auth0 fixtures. Firmware CI additionally covers synthetic host tests/helpers and cross-builds only, not flashing or real sensor/native acceptance; verify exact remote run/head before claiming success. Neither CI workflow establishes native or physical sensor acceptance.

Preserve concurrent firmware worktrees; coordinate any pressure-less duration/quality contract change before implementing it. Do not fabricate breath duration, a sober/zero reading on no trigger, or calibrated BAC. The backend delivery itself did not change firmware. The separate diagnostic foundation is documented in `firmware/README.md` and `docs/DEVICE_CONNECTIVITY.md`: actual USB/Wi-Fi/device-auth heartbeat/poll are verified, while sensor/ADC/sampling/uploads remain disabled and physical assembly/duration semantics are still gated.

Figma is STRICTLY READ-ONLY, including comments and creations. Known board: https://www.figma.com/board/XlYEabKISK95kAu1XfxaCB/Swamp-Hacks . Load `swamphacks-planning` for event resources and standing project guidance.

STOP and proactively report any material client-facing decision/change with `=== LIAM / iOS IMPACT ===`: what/why/exact client actions/endpoint and payload examples/BREAKING or NON-BREAKING. Includes auth, IDs, schemas, states, timestamps, units, NFC/QR, errors, polling/realtime and app behavior. Firmware-driven contract changes also require `=== BACKEND CONTRACT CHANGE ===` before implementation/merge.

Inspect status, all branches, latest remote state, README/code and teammate work before edits. Never develop/commit on main without explicit permission. Use focused branches from current appropriate base. No destructive Git operations, force pushes, shared history rewrites/rebases, discarded changes, branch takeovers/deletions or unchecked merges. Do not auto-merge unfinished work.

Nicholas delegates GitHub publication and merge decisions. Commit reviewed owned work in focused chunks, push feature branches regularly and merge to main independently when the live-base combined diff, relevant tests/builds/CI and collaboration gates show readiness. Verify exact remote SHAs and the actual merge result; report branch/PR links. No separate routine commit/push/ready-merge permission is needed. Do not develop directly on main, bypass protections, force-push, rewrite shared history, merge unfinished work or include unrelated dirty work. This supersedes older no-commit/no-push and permission-required merge notes, not safety/collaboration gates.

Prioritize one reliable end-to-end demo. Check existing SwampHacks resources before infrastructure choices. Keep REST/JSON straightforward and firmware HTTP simple. Server owns identities, short-lived exclusive single-use associations, lifecycle and private history. NFC/QR scans identify a unit; authenticated confirmation arms it. Sessions reduce stale association but cannot prove who actually blew into a shared device. Treat raw MQ-3 data separately from estimates; no certified BAC, medical-accuracy or safe-to-drive claims. Clearly label simulated data/authentication. Never log or commit secrets.

`docs/API.md` is the human-readable integration contract. Keep request/response/error examples synchronized with actual OpenAPI and tests. Record significant choices briefly in `docs/DECISIONS.md`. Follow test-driven-development; verify startup, migration, private ownership, expiry, retry idempotency, concurrency and simulator over real HTTP. Never infer hosted/Auth0/iPhone verification from local simulated tests.

After meaningful work report COMPLETED; BRANCH (commits/files/merge readiness); CURRENT ARCHITECTURE (relevant updates); LIAM / iOS IMPACT when applicable; HOW TO TEST (exact commands); NEXT RECOMMENDED STEP; BLOCKERS / QUESTIONS (actual only), using `=== ... ===` headings. Before recommending merge verify latest main, tests/startup/demo/docs match, no secrets/unrelated changes and Liam impact.
