# kickBAC backend handoff — Liam / iOS agents

### PROPOSED: Bluetooth tap unit — December 24, 2026

=== LIAM / iOS IMPACT ===

=== BACKEND CONTRACT CHANGE ===

Owner Nicholas/backend and firmware. Draft PR #49, branch `docs/tap-unit-design`, base
`df34063`. Not merged.
**Design only, not approved.** Nothing is built, deployed or migrated. The live API
is unchanged: schema 8, 38 operations. **No client action yet.** Please read
`docs/tap-unit/SERVER_AND_APP.md` and `docs/tap-unit/UNIT_PROTOCOL.md` and object to
anything that does not fit the app before anyone implements it.

What is proposed: a battery-powered breathalyzer that talks to the phone over
Bluetooth. The app carries the unit's signed result to the server unchanged. The
server still owns sessions, expiry and history, and the app never holds a device
credential.

**NON-BREAKING for existing builds.** Three routes are added and no existing request
or response changes:

- `GET /v1/devices/{device_id}/unit`
- `POST /v1/sessions/{session_id}/relayed-measurements`
- `GET /v1/measurements/{measurement_id}/signal`

There is one new error code, `signature_invalid` (422). A Bluetooth unit's session
lasts 120 seconds instead of 60; the app already reads `expires_at`.

What the app would add, once approved: a Bluetooth connection, the start and result
steps, saving the signed bytes before upload, and retries. It needs
`NSBluetoothAlwaysUsageDescription` and no paid Apple account. Two current behaviors
would have to change for a real unit: `startFromScan` requires `device.online`, which
a Bluetooth unit never sets, and the app link runs a six-second demo that saves 0.00.
A tap on a real unit must never create a made-up reading.

Questions for Liam:

1. Can the app own the Bluetooth steps in `SERVER_AND_APP.md`, in that order?
2. History hides readings without a BAC, and a real unit's BAC stays null. How should
   "Sensor response: 4.4 times clean air" appear, if at all?

Verified: a server prototype outside this repository passes every existing backend
test plus 25 new ones, and accepts a record signed by the firmware's crypto library.
A firmware feasibility build compiles. Not verified: any hardware, phone or Swift code.

### API back online with an empty database — December 22, 2026

=== LIAM / iOS IMPACT ===

Owner Nicholas/backend. Branch `deploy/circlenineteen`, base `d7ff445`.
**NON-BREAKING contract:** base URL, Auth0 settings, endpoints, schemas and payloads
are unchanged (schema 8, 38 operations). No app source was changed.

Merged: PR #47 merged this branch at `0e37470` into `main` as `05c392f` on
December 22, 2026. All five backend and firmware checks passed on the merge commit.
The iOS checks did not run because no iOS file changed. The merge itself needs no
client action.

What happened: the original server was destroyed with its database and backups.
`https://api.kickbac.vodka` now runs on a temporary host with a **new, empty
database**. Auth0 accounts are separate, so users keep the same login and user ID.
Their server-side profiles, parties, readings, game results and points are gone.

Client action:

- Expect existing users to have no profile, party, history or points, and let them
  set up again. Clear a cached party or game when the server no longer has it.
- Keep every local reading and its original UUID. If a build already marked readings
  as Synced, those server copies no longer exist. Sending the same UUID and payload
  again is safe and is accepted as a new save.
- Do not change the API base URL.

Verified from Nicholas's PC: health, 38 operations, 401 without a login, and the
certificate chain the firmware trusts. Not verified: a real phone login or any native
flow. The original XIAO was returned, so no physical unit is online. NFC links are
unchanged.

Backend and firmware work now happens in `D:/nicho/kickbac/repo` on homedante. Your
branches and checkouts were not touched.

### Final iOS release publication — October 18, 2026

=== LIAM / iOS IMPACT ===

Owner Liam/iOS. Liam explicitly authorized committing all current work and merging
the final version into main. Release snapshot `edc66c2` on `liam/party-setup`
includes onboarding appearance/session gating, NFC-triggered local 0.00 App
readings, random touch demos, party setup cancellation, atomic resolve/current
adoption, quiet Party UI and nearby host-authoritative Trivia. Main `aa90d4c` was
integrated cleanly as `d5bf2a1`; no backend/firmware source changes versus main.
NON-BREAKING REST integration; existing endpoints/schema/payloads unchanged.
App readings remain local; no sensor measurement or cloud-sync claim is made.
Native fixtures and Debug/Release builds are release gates; PR/merge readback
will be recorded after publication. Two-phone physical gameplay acceptance
remains separate from encoded host/guest model checks and installation evidence.
No external teammate message was sent. Historical uncommitted/blocked notes
below are superseded by this release and current deployed API documentation.

### Latest Liam adoption and nearby Trivia — October 18, 2026

=== LIAM / iOS IMPACT ===

Remote main aa90d4c and live OpenAPI confirm PR40 party resolve/current and PR43
App readings deployed. These supersede the historical unavailable-endpoint notes
below. Liam adopted atomic same-tag resolve for both phones, server current-party
restoration and explicit previous-membership conflict recovery. Shared Trivia uses
an encrypted nearby iPhone connection with host-owned rounds, real peer readiness,
turns, answers and standings. Backend game-instance routes alone do not synchronize
rounds. Client changes are local/uncommitted; no backend mutation/deployment or
external notification performed. Detailed source/validation/physical limits:
[ios/NEARBY_TRIVIA_HANDOFF.md](../ios/NEARBY_TRIVIA_HANDOFF.md).


### Latest Liam NFC demo and game-entry change, October 18, 2026

Owner Liam/iOS; local uncommitted `liam/party-setup`, base `03a8817`, no PR/merge.
Liam explicitly says the hardware does not work and requests fake NFC-triggered
0.00 readings, with random values only for the touch/hold demo. Configured NFC
links now run a six-second local App reading instead of invoking sensor arming or
party/game check-in POST. Simulated records retain local/source/owner separation;
no device measurement or actual breath/BAC acceptance is fabricated. Existing
API validation and firmware are unchanged. NON-BREAKING; endpoint/schema/payload
examples unchanged and no server action required for this local demo.

Game-entry UI now invites active party clients once per OPEN Trivia game using
the deployed game list, and Join opens the reading page directly. Shared rounds,
participant readiness, turn/question/deadline/answer/reveal/scoring state still
need a backend contract; see `ios/NICHOLAS_TRIVIA_HANDOFF.md`. Do not infer working
multiplayer from separate local state machines or client polling. No external
notification or two-phone acceptance is claimed. Party/Practice/Trivia fixtures,
Party source guards and signed Debug passed; native app-link handling on Liam's
iPhone saved a new local value 0 with duration 6 seconds. Build/install evidence
and the exact UI changes are in `ios/PARTY_HANDOFF.md`.

### Latest Liam signed-out onboarding gate, October 18, 2026

Owner Liam/iOS; local uncommitted `liam/party-setup`, base `03a8817`, no PR/merge.
Onboarding is now the root screen after credential restoration whenever signed
out, including normal launch, logout and expiry. It remains through OTP/profile
completion and returns to tabs only after signed-in completion. This replaces the
old optional modal triggered only by Sign in or NFC. Pending NFC targets remain
deferred until completion; a device sheet cannot bypass unsigned onboarding.
NON-BREAKING; auth provider, endpoints, schemas, payloads and backend unchanged;
Nicholas has no required client/server action. No external notification claimed.
Signed Debug, AuthContractChecks and focused NFC/Party source guards passed.
Installation remains pending: devicectl reports Liam's iPhone unavailable (4016);
the other connected phone was not used. Native logout,
expiry and OTP/profile interaction acceptance remains separate from compilation;
no live SMS or account logout was performed by the agent. Build log:
`/tmp/kickbac-onboarding-session-gate-debug.log`.

### Latest Liam atomic linked-party client gate, October 18, 2026

=== LIAM / iOS IMPACT ===

Owner Liam/iOS; local uncommitted `liam/party-setup`, base `03a8817`. Fresh
creation now uses the frozen POST `/v1/parties/resolve` contract from remote
`backend/device-party-resolve` documentation head `cdba99b`, with a persisted
request UUID/body and no legacy create-then-bind fallback. Confirmed matching
device binding is required before showing a new party. Legacy uncertain creates
recover read-only by UUID; existing unlinked parties retain explicit repair.

**Deployment blocked:** public OpenAPI lacks resolve/current; a fresh unauthenticated
resolve POST returned HTTP405/not_found. This client preparation is an intentional
behavior change, not evidence of deployed backend support. Nicholas must implement,
test and deploy the frozen transaction/idempotency/migration contract. The temporary
operator grant only repairs an already saved party. Detailed forwardable handoff,
exact command, verification and remaining gates:
[ios/NICHOLAS_PARTY_LINK_HANDOFF.md](../ios/NICHOLAS_PARTY_LINK_HANDOFF.md).
No backend change/deployment, permission bypass, bulk cleanup, commit/push or
external notification occurred. Party integration checks, focused wiring guard
and signed Debug build passed; devicectl confirmed iPhone installation. Successful
authenticated atomic setup remains blocked on backend deployment.

### Latest Liam reading presentation and database-sync request, October 18, 2026

Owner Liam/iOS; local `liam/party-setup`, base `03a8817`. The idle circle no
longer shows Connect a breathalyzer; that text appears only in the bottom capsule,
without clock/duration. The touch countdown alone shows remaining seconds. Removed
repeated simulation/storage banners and profile footnote; generated values retain
a concise App reading label, and device diagnostic copy says Test reading while
underlying source/acquisition/numeric BAC validation stays unchanged. Local saved
records are preserved and already appear in history.

**BACKEND WORK REQUIRED, NOT IMPLEMENTED:** Liam requests database persistence for
app-generated readings. Fresh live OpenAPI still exposes only device-authenticated
measurement POST plus user GET history/summary; there is no user app-reading POST.
No client-generated value has been uploaded or represented as a physical reading.
Forward `/tmp/kickbac-nicholas-reading-sync-handoff.md` from Liam's Mac to Nicholas.
It proposes a separate authenticated owner-scoped resource, explicit app_generated
source, stable local UUID/exact-payload retry, server receipt, cloud history and
deduplication. Final contract/deployment must precede iOS upload adoption. No device
credential, fake raw sensor data, production arm or database write was used.

Actual native acquisition and local-reading persistence fixtures passed; five
acquisition source guards and whitespace passed. Signed Debug passed; log `/tmp/kickbac-reading-copy-debug.log`. devicectl
confirmed installation and Home launch on Liam’s connected iPhone. No visual,
physical-sensor or database-sync acceptance was performed. No commit/push/deployment
or external notification was performed.


### Latest Liam request: device-based single active party and Delete party

October 18, 2026. Owner Liam/iOS; local `liam/party-setup`, base `03a8817`.
**=== LIAM / iOS IMPACT === immediate UI uses existing close operation;
requested backend behavior/policy change is NOT implemented or deployed.**

Liam rejects a code-only workaround after failed linking. He wants the registered
device ID to resolve its current OPEN party and join it, or atomically create a
named, coded, device-bound party with the requester as host when none exists.
One OPEN membership per user (including hosting) must be enforced across all
create/join routes and concurrent requests. A separate per-user assignment grant
is not the requested product flow. Keep real authentication/device/test privacy
and ownership rules; publish the final contract before iOS adopts it.

Liam then reported about twenty accidental parties and narrowed immediate work
to a Settings icon beside the party name containing Delete party. Local UI now
has that host-only action with a confirmation explaining history retention. It
uses POST `/v1/parties/{party_id}/close`, verifies CLOSED/unbound before clearing
local selection, and hides closed parties from the active list. Busy/error/OPEN
responses cannot report successful removal. Public OpenAPI was refreshed and
confirms no party-record DELETE exists. No mass cleanup or permanent database
purge was performed. No grant, new route, deployment, commit or push was made.
The code-only setup escape and pre-binding invitation-code display are removed.

Forwardable handoff prepared for Liam:
`/tmp/kickbac-nicholas-party-handoff.md` (on Liam's Mac; forward the file, not just
this local path). It covers the proposed atomic endpoint, membership constraints,
retry/concurrency, existing duplicates, delete semantics, acceptance and source map.
This supersedes the earlier one-account-grant workaround as the requested final
product design; that old route remains the current deployed implementation.

Actual Swift party/removal fixtures and the backend close/game/device-release
fixture passed. An initial full build hit a concurrent Home/Trivia argument-order
change; that ordering was corrected in the shared source and signed Debug rebuilt
successfully (`/tmp/kickbac-party-delete-debug.log`).
The old Demo-specific PartyTransparency source guard currently fails against
concurrent Home practice changes; its four other guards passed. Acquisition guards
and whitespace passed. devicectl confirmed installation and launch with `--show-party` on Liam’s
connected iPhone. No live deletion or visual/native acceptance was performed.


### Latest Liam Party restoration fix and host-grant blocker, October 18, 2026

Owner Liam/iOS; local `liam/party-setup`, base `03a8817`.
**=== LIAM / iOS IMPACT === NON-BREAKING; existing contract unchanged.**
Fixed tab/owner presentation cleanup deleting the persisted selected party.
Returning to Party preserves the current room; relaunch restores selection.
Your parties uses GET `/v1/me/parties` to recover server memberships, including
parties whose local selection was cleared by older builds. Host/game controls
show the linking requirement and preserve the saved party for retry.

**BACKEND OPERATOR ACTION NEEDED:** Liam reports the Retry linking message about
host assignment permission. Source and isolated backend tests confirm that
PUT `/v1/parties/{party_id}/device` rejects a host lacking the per-device grant.
Verify the exact registered unit (current sticker is `kb-demo-01`) and Liam's
current verified Auth0 subject, then use the existing operator command against
the deployed configured database:

```sh
python -m kickbac.cli grant-party-device kb-demo-01 '<verified-current-Auth0-subject>'
```

The quoted subject is a placeholder, not a phone number, credential or fabricated
identity. No policy bypass/client grant endpoint/new deployment is required.
No production grant or operator notification was performed by this chat. After
approval, retry linking the existing saved party; do not create a replacement.
Success should return its device_id, enable the client's game action, and let
other signed-in users join that open party through the same scanned device ID.

Swift restoration regression changed red to green; party/pagination/account/
retry tests and two targeted backend grant/binding/game-snapshot tests passed.
Signed Debug, acquisition/source/branding/whitespace checks passed. Build log:
`/tmp/kickbac-party-resume-debug.log`; details in `ios/PARTY_HANDOFF.md`.
devicectl confirmed installation and Party launch on Liam’s iPhone. No
commit/push/merge, backend deployment or physical/live acceptance claimed.


### Latest Liam automatic NFC party joining, October 18, 2026

Owner Liam/iOS; local `liam/party-setup`, base `03a8817`.
**=== LIAM / iOS IMPACT === NON-BREAKING; API contract unchanged.**
A Party-tab device scan directly sends the existing authenticated
POST `/v1/parties/join` with `{"device_id":"<scanned unit>"}` and opens the returned
party on success. The extra device-status read, found status and Join party
confirmation are removed from joining. Join with code remains available; actual
join errors retain concise recovery. Joining never arms a test, and server
membership/authorization rules remain intact. No endpoint/schema/server action.
Signed Debug, party integration and acquisition/source checks passed. Log:
`/tmp/kickbac-auto-join-debug.log`; details in `ios/PARTY_HANDOFF.md`.
devicectl confirmed iPhone installation and Party launch; physical NFC/live
joining remain unverified. No publication or teammate message.


### Latest Liam Home repeat-test control, October 18, 2026

Owner Liam/iOS; local work on `liam/party-setup`, base `03a8817`.
**=== LIAM / iOS IMPACT === NON-BREAKING; API contract unchanged.**
After a completed Home reading, Test again appears beside the duration (stacked
at accessibility text sizes). It clears the completed display and selected unit,
returns the circle to the existing NFC tap prompt, and sends no request. The next
fresh tag starts a new session through the existing authenticated scan flow.
Active/busy tests cannot be reset. Saved history, private results, game check-ins
and concurrent Party/NFC work remain intact; no endpoint, schema, payload,
firmware or server action changed.

DeviceSessionChecks passed, including active-reset refusal, clearing a completed
null-BAC result without rearming, terminal persistence cleanup and a fresh
scan producing a different session. PartyIntegrationChecks, acquisition/source
and branding checks, whitespace checks and signed Debug passed. Log:
`/tmp/kickbac-home-repeat-debug.log`. devicectl confirmed installation and launch
on Liam's connected iPhone. Rendering, physical NFC and live sensor acceptance
remain unverified. No commit, push, merge or teammate message was made.


### Latest Liam Party NFC interface restoration, October 18, 2026

Owner Liam/iOS; local work on `liam/party-setup`, base `03a8817`.
**=== LIAM / iOS IMPACT === NON-BREAKING; API contract unchanged.**
Party restores the approved NFC tap animation for create/join/link/invite and
removes QR scanning, raw device input and My check-ins from that page. Existing
Shortcuts device links received on Party remain in the Party confirmation flow,
separate from concurrent Home scan-to-test work. Create then host-link and device
joining use existing authenticated operations and operator authorization; no new
endpoint, schema, payload or server action. Party taps never arm a test.
Signed Debug, party integration and acquisition/source/branding checks passed.
devicectl confirmed iPhone installation and launch with `--show-party`; physical
scan, visual interaction and live writes remain unverified. Details and
log: `ios/PARTY_HANDOFF.md`. No publication, merge or teammate notification claimed.


### Latest Liam UI refinement — Party layout restored

Owner Liam/iOS; `liam/party-setup`, implementation `b55180fcd21a798c1b6017f92e4b7b86145d24a6`, source base
`75ad558728d78fbbc34fb12496f5532f1cc6060f`. Fetched/read main
`8f60967d783adddcd02abc0b5e8e54e9935b8d8c`; its firmware communication update
requires no client action and was not merged during this UI pass. No PR merge,
branch deletion, backend deployment or teammate notification was performed.

**=== LIAM / iOS IMPACT === NON-BREAKING UI only; contract unchanged.**
Restored the mint join card, readable full-width primary buttons, compact forms,
header options and approved overlapping game picker in the live flow. Liam's
latest request explicitly removes sample/preview/local/unsaved captions from
Party/Trivia, superseding the earlier UI copy requirement below. Real private
check-in validation, null BAC/manual acquisition notices and exact request retry
semantics are unchanged. No new endpoint/schema/payload example or server action.

Unsigned Debug/Release and signed Debug passed; exact staged UI source also
built independently, excluding preserved concurrent device-link edits. Party
integration, Trivia, branding and acquisition/session guards passed. `devicectl`
confirmed install/launch on Liam's iPhone. Only Liam's supplied screenshot was
visually inspected with his explicit authorization; no fresh capture, computer
use, Device Hub, native UI/VoiceOver, real party write, physical sensing, NFC or
shared-gameplay acceptance is claimed. The installed working-tree build also
includes concurrent device-link edits that are excluded from this UI commit.
Commands/logs and remaining gates: `ios/PARTY_HANDOFF.md`, `ios/TRIVIA_HANDOFF.md`.


### Latest Liam client integration — deployed-party consumers, local Trivia

Owner Liam/iOS; branch `liam/party-setup`, implementation head `c06192f73e5c2755f4961aa6c65e0c47811ad81f`;
base `ef08fa8`, main `a0bd77bcb79766f91de6746e0ab02fa992f4b337` integrated by merge `de47523`.
This supersedes the older client0e5a6e4/PR32-only status below. No PR merge,
branch deletion, backend deployment or firmware change was performed.

**=== LIAM / iOS IMPACT === NON-BREAKING consumer adoption; server contract unchanged.**
The Party tab now calls authenticated create/join/read, host bind/unbind/close,
member leave and Trivia game-instance create/read/close. Server codes and QR/manual
fallback replace live KICK26/NFC claims. Device binding still requires the existing
backend-only operator grant; the phone cannot grant itself permission.

Explicit POST `/v1/parties/{party_id}/check-ins` sends
`{"check_in_id":"<persisted UUID>","device_id":"<assigned unit>","game_instance_id":null}`;
null is party-only. Selecting a server instance supplies that exact game UUID.
Canonical UUID, exact body and route are account-scoped and durably saved before
send. Retry/relaunch reuses them after ambiguous failures; changed UUID/payload
cannot replace a pending request or bypass idempotency conflict. Only a fresh
explicit domain rejection enables deliberate discard. Accepted terminal replay
recovers the original session; a new deliberate attempt gets a new UUID.

The returned session is adopted into Home's existing DeviceSessionStore, with
owner/device/session/acquisition validation, existing polling/cancellation and no
second legacy arm. Private GET `/v1/me/check-ins?limit=50&offset=0` supports paging,
retry/deduplication, same-session resume and account isolation. Manual acquisition
keeps `breath_duration_ms:null`, actual `sample_duration_ms`, manual notice and null
BAC. Release never auto-runs a demo sample or uses one to advance a real check-in.

Trivia questions/turns/answers/points/podium remain local, unsaved and unshared.
Liam's subsequent UI request supersedes the earlier visible-disclosure requirement:
omit sample/preview/local/unsaved captions from Party/Trivia. No result/award is
submitted. Member count is server data; no public roster/leaderboard is fabricated
from private histories. Old Party fixtures remain Debug-only. Approved logos/cards
are retained and the live flow now reuses the overlapping game picker.

Evidence: public live OpenAPI fetched as33 operations with manual metadata; actual
Swift retry/session/API/account/history/acquisition fixtures passed, alongside
Auth/Profile/RecentGames/PartyPreview/Trivia/HomeGauge and source/branding guards.
Final unsigned Release and signed Debug passed with Xcode-beta using
`/tmp/kickbac-profile-build`. `devicectl` confirmed install/launch on Liam's iPhone.
No screenshots/vision/Device Hub or rendering/native NFC/physical sensing/real
party write/shared-gameplay acceptance was performed. Full commands, source map,
logs and limitations: `ios/PARTY_HANDOFF.md`, `ios/TRIVIA_HANDOFF.md`.

PR32 remains OPEN/DRAFT/UNMERGED at f9cbce63553712806b8d39760261975e5f817088.
Its existing green native job is not evidence for this newer branch. Main already
contains its acquisition compatibility; its older bundled UI was not cherry-picked
or merged over Liam's newer work. No teammate notification is claimed.

Remaining client acceptance: real signed-account create/join with server code,
operator-approved binding, live same-session reservation/result/history recovery,
concurrent-user exclusion and account/relaunch tests. NFC provisioning/Universal
Links, physical acquisition and shared gameplay/consented BAC visibility remain
separate gates. No existing API consumer action is required beyond adopting this
updated app; old required-Int clients still need the documented manual decoder fix.

This replaces the older local/unpublished-profile handoff. **Backend profile, phone source, deployment, auth-cache fix and games are published and merged. Games are live.** Preserve Liam's actual local/unpublished SwiftUI work; no UI redesign, branch takeover or provider reprovisioning is requested.

## Read first — final consolidated backend release

**Both backend requests are LIVE.** The concise, forwardable
**[FINAL_BACKEND_HANDOFF.md](FINAL_BACKEND_HANDOFF.md)** contains exact routes,
payloads, receipts, retries, client actions, saved-Wi-Fi status and verification.

- Atomic device-party resolve/current-party policy: PR #40, merge `9d52390`.
- App reading POST/history/summary: PR #43, merge
  `d92a640b9a6f68b3986d27e889085cc85937f002`; immutable runtime `4a29218`,
  schema 8 / 38 operations, activated 2026-10-18T10:53:55 UTC.
- Parent 641 tests, target 70, separate SPEC/QUALITY, exact PR/main CI,
  retained backups/private 7→8 preservation/final migration and public contract
  readback passed. Original owner-linked demo remains COMPLETE/exactly once.
- Saved-Wi-Fi firmware PR #41 is merged; lifetime reconnect and reset restore
  are documented in [SAVED_WIFI.md](../firmware/SAVED_WIFI.md). Device bearer
  remains RAM-only: Wi-Fi restore is not standalone authenticated cold boot.
- **=== LIAM / iOS IMPACT ===** App routes are additive/NON-BREAKING. Adopt the
  existing frozen App contract now; preserve local UUIDs/payloads, owner-scoped
  outbox and guest records until explicit assignment, validate receipts before
  Synced. Party one-OPEN-user/automatic binding policy is intentional. No iOS
  edits or native sync/NFC/two-phone acceptance were performed by backend.

All older pending/source-only/schema-count statements below are historical
checkpoints, not current deployment status. Do not resume superseded app work.

### Historical App reading implementation checkpoint — now deployed above

Ownerbackend, `backend/app-reading-integration`, base0d43f61; runtimecandidate
`4a29218b1516f285d7b419edcfe0f18258064a6d`. Actualappregistered schema8/38operation
source passes parent641combinedtests, including13realHTTPcases with receipt,
canonical replay/privacy/page/summary/restart/concurrentUUID/quota. Ruff/83files
format/compile/simulator pass, populatedbackup8verified. The one parentfullrun
stalebackup7expectation was corrected and full suite rerun green; no fake pass.
Independentreview/exactCI/immutable7→8private-copy/backup/activation/publicreadback
are still gates; current liveparty7/35 is unchanged by sourcepublication.

**Additive/NON-BREAKING; no app edits.** Exact[App contract](APP_READINGS.md):
POST/GET `/v1/me/app-readings`, GET `/v1/me/app-reading-summary`. Save allfivekeys
`reading_id`existingUUID,strictfinite`value`0..1,awareISO`recorded_at`,strictint
`duration_ms`1..60000,literal`source:"app_generated"`. Receipt adds opaquevalidated
owner`user_id`/server`received_at`;201new/200canonicalexactretry/409changed/404foreign.
32KiBbody,60newaccepted/minute+RetryAfter429,acceptedretryexempt,privateallno-store.
Page/summaryseparatefromdeviceledger; generatedvalues are not physicalestimates.

Liam adopts only after verifieddeployment: preservePracticeReadingStore localUUIDs/
payloads/records,owner-scopedoutbox,matchingreceiptbeforeSynced,retry/relaunch/
UUIDdedupe. Guestrecordsremainlocal until explicit accountassignment; no automatic
cross-owner upload or deleting the only copy. No devicebearer/session/ADC/points
changes or UIredesign. Native offline+secondphone/account acceptance remains Liam's.
Linkedpartyresolve/current below ISalreadydeployed; no need to wait on Appresource.

### LIVE linked-party resolve — client can adopt now

**Deployed2026-10-18T10:29:53UTC:** schema7/35operations, immutable runtime
`768e992e15c9c7decfb963264e30159eb818abcd`, release
`/opt/kickbac/releases/party-resolve-768e992-20261018T102303Z`.
[PR40](https://github.com/spherohero/kickbac/pull/40) head9b59021 merged
`9d523902dc97595fe5982fbd1fa3e54abfe59187`; parents/tree/remote ancestry verified.
Public OpenAPI exactly matches candidate and protected new routes401/no-store
without auth. Independent SPEC+QUALITY,588combined tests,36target tests,
retained backup/private-copy6→7 exact old-data preservation, finalbackup/actual
PID/cwd/92manifest hashes/schema integrity/FK/postbackup/services passed. No
production fixture/user/arm/grant or party cleanup was performed.

**Liam's exact action:** adopt already-frozen authenticated
`POST /v1/parties/resolve` `{request_id:<persistedUUID>,device_id:"kb-demo-01",name?}`.
Defaultname`Party`;201created/200joined or acceptedreplay, response`{action,party}`
already device-bound. No operator grant or legacycreate/bind fallback. Preserve
UUID/body across retry; changed409/foreign404. Current restoration may use
`GET /v1/me/parties/current` →PartyResponse|null; legacyduplicates409
`active_party_conflict` with own `current_parties`/`has_more`, no silent switching.
Delete remains existinghostPOST/close{}; confirmCLOSED/device null before clearing
activeUI, private readings/game histories remain. OneOPENuser policy is deliberate
behavior change across all create/join paths; no app source altered by backend.
Exact[contract](DEVICE_PARTY_RESOLVE.md)/[release proof](BACKEND_RELEASE_VERIFICATION.md).

Appreading POST/GET/summary target remains NOTDEPLOYED and in separate worker;
do not add upload claims/outbox acceptance until its own release. SavedWiFi task
is firmware-owned. Lower pendingparty/schema6 entries are historical checkpoints.
Native authenticated successful resolve/two-phone/NFC acceptance remains Liam's.

### Final consolidated scope — parties, App readings, saved Wi-Fi

Nicholas's forwarded `combined.md` is the final reference. Finish atomic linked
parties first; separately add private App reading persistence without touching
Liam's existing local records/dirty app work. Frozen App contract:
[APP_READINGS.md](APP_READINGS.md): authenticated POST/GET `/v1/me/app-readings`,
GET `/v1/me/app-reading-summary`; existing local UUID/value/aware recorded_at/
actual hold duration/source `app_generated`,201new/200exactretry/409changed.
Strict finite value0..1, duration1..60000ms,32KiB body,60new saves/minute with
accepted replay exempt. Separate owner ledger/summary, no device/session/rawADC/
physical BAC or point fabrication. These routes are targets, NOT deployed yet;
Liam adds owner-scoped outbox/receipt validation/dedupe only after release proof.
Keep guest records local until explicit account assignment, preserve every local
record on failures. Additive API; no backend takeover of iOS/presentation.

Nicholas also explicitly requests the powered ESP32 continually try one privately
saved Wi-Fi network at boot and after loss, with capped retry delays/no hot loop.
Firmware owner handles private network entry/on-device persistence/reconnect;
never request the password in chat, hardcode it in Git, change eFuses/security
state or infer encrypted NVS. This does not change device/App reading semantics.
Client/backend party/App work remains independent. Device bearer cold-boot
bootstrap policy must be stated separately from saving a Wi-Fi connection.

### Device parties / one current party — implemented source, release pending

Published runtime checkpoint768e992; parent combined588tests/lint/77-fileformat/
compile/simulator pass, including3actualHTTP resolver lifecycle/restart/race cases.
This supersedes the earlier missing-endpoint RED checkpoint below. Independent
review/exact CI and target retained backup/private-copy preservation/activation
are still required; live33/schema6 is not yet the new35/schema7. No UI edits or
production party cleanup. App reading implementation follows this release.

Owner backend, `backend/device-party-resolve`, base22c1215; frozen contractcdba99b
was published before implementation. Exact publishing PR/head/check/deployment
will be recorded with finished source. Nicholas forwarded Liam's requested
change; this is NOT permission to touch Liam's Mac dirty/untracked app work,
switch/reset/rebase his branch or merge PR32.

**Additive API, intentional membership/assignment policy change:** replace
create→operator grant→bind with authenticated `POST /v1/parties/resolve`:
`{request_id:<persisted UUID>,device_id,name?}`; default name `Party`. Response
`{action:"created"|"joined",party:<PartyResponse>}`,201new/200join or accepted replay,
already bound on creation. Existing-party scans retain host/name/code. Same party
is idempotent; other OPEN membership409 `active_party_conflict` with only own
current-party context for explicit member leave/host close. All legacy create/
code/device joins share one-OPEN-user policy; current restoration uses new
`GET /v1/me/parties/current` (PartyResponse/null), never silently switches.

Delete UI keeps existing `POST /v1/parties/{id}/close` `{}`: verify CLOSED/unbound,
then clear active view. Open games end/code invalidates/unit released; metadata,
private measurements/results/check-ins remain. Source will require schema7;
007preserves every legacy row/duplicate membership until explicit close/leave.
Fresh liveRO09:53UTC found one account with6OPEN unbound memberships, not the
reported20. No production cleanup or reading deletion has occurred.

Exact examples/errors/retries/policy/migration plan:
[DEVICE_PARTY_RESOLVE.md](DEVICE_PARTY_RESOLVE.md), [API.md](API.md),
[PARTIES.md](PARTIES.md). Public device GET stays read-only, no test/firmware/
credential/BAC/point change. Client adoption waits for deployed OpenAPI/readback.
Parent actualHTTP RED observed405 for missing resolve endpoint; worker TDD and
concurrent HTTP acceptance running. No native NFC/multi-phone claim.

### Firmware communication runtime — no client action

New authorized firmware-only restart change: `firmware/persistent-device-auth`,
base `aa90d4c`; publishing PR/head records exact readiness. Explicit private
default-No opt-in saves SAME registered bearer; boot restores saved Wi-Fi/auth
before trusted TLS-gated heartbeat/poll. [AUTONOMOUS_BOOT.md](../firmware/AUTONOMOUS_BOOT.md)
discloses unverified NVS encryption, block/corruption behavior and RAM-only pending
outbox limitations. **NON-BREAKING/no app action**: identity/credential/server/API
fields/examples/session expiry/measurement source unchanged, no app edits or new
remote-start. Full host/41Python/Ruff/all3builds/focused review pass; physical
power-cycle/accepted-history reconciliation still requires actual evidence.

Firmware-only saved Wi-Fi change: `firmware/saved-wifi-recovery`, base `22c1215`;
physical runtime `9b0ca25`, [PR41](https://github.com/spherohero/kickbac/pull/41).
Actual opt-in NVS save/software-reset restore (bearer-only re-entry) and powered
hotspot-loss/backoff/return with authenticated heartbeat passed. Subsequent server
readback advances inside30s, accepted demo preserved exactly once. Physical cable
power-cycle/bearer persistence not claimed; no new arm/upload/app changes.
publishing PR/head gives exact state. [SAVED_WIFI.md](../firmware/SAVED_WIFI.md)
defines explicit unchecked private opt-in for one NVS network, lifetime capped-
jitter reconnect, session/pending-payload fencing and RAM-only bearer bootstrap.
**NON-BREAKING/no app action**: API endpoints/fields/examples/session expiry/raw
units/measurement meaning unchanged; no server/iOS edits. Host/Ruff/all3builds
pass; hardware save/reboot/outage results are separate. Previously accepted
simulator measurement is preserved; no new live user/arm/upload is required.

New firmware-owned explicit mock uploader: `firmware/explicit-mock-uploader`,
base `8f60967`; exact publishing head/PR records state. [MOCK_DEMO.md](../firmware/MOCK_DEMO.md)
documents one USB session-bound command AFTER actual signed-in app arm. Uses
existing device POST `/v1/device/measurements` with synthetic1200adc_counts/2500ms,
`source:simulator`, `measured_at:null`; full matching200/201 ACK and immutable
bounded original-payload retries. **NON-BREAKING/no app edits**: existing paths/
schemas/states/identity/units and simulator interpretation unchanged. Full host,
15operator tests/Ruff/all3builds/independent review and isolated real-HTTP ACK/
replay/history/restart pass; actual user→ESP32 upload remains physical gate.
No owner selection, fake user, live operator arm, ADC or BAC. Liam owns all iOS.

Flashed/runtime source `49e8d5a4dfc41b193fffdc2cfa9f857d98e900aa`; actualCOM3
capture heartbeat12..28/idle poll31..73. Startup/PASS marker missed, observer
returned1 for missing marker, not a captured network failure. Independent
post-helper persisted heartbeat advanced08:50:19.816042→08:50:35.474722UTC with
age0.749303/5.572119s, schema6. This supersedes old offline checkpoint for that
bounded observation, not a soak guarantee. Serial released. No app work requested.

Firmware owner `firmware/operational-connectivity`, base `a0bd77b`; publishing PR/
commit records head/state. Normal `xiao_device` boot keeps its initial trusted
connection instead of requiring intentional disconnect/rejoin. `xiao_wifi` retains
that separate diagnostic; its failure is NOT claimed fixed. Device transport/
500/502/503/504 faults immediately invalidate acquisition tickets, then retry only
that endpoint up to3times with2/4/8s waits. Auth/schema/identity faults and exhaustion
remain fail-closed. Original session expiry/pending bytes are not reassigned.
**NON-BREAKING/no app action**: endpoints, payload examples in API.md, states,
auth, units and successful nominal10s/2s cadence unchanged; no iOS edits. Host
suite/Ruff/all3cross-builds pass; independent focused review approved no-ADC flash.
Source/physical result above; no fabricated startup/network/fault-recovery claim.
ADC/sampling/uploads remain off; communication is the only task here.

### Latest ownership — Liam controls all remaining iOS work

Nicholas's newer direction: Liam is back and controls the rest of the app.
This **ends** the temporary backend-led iOS implementation, including the
previously lifted04:00 cutoff below. Backend stopped client worker
`deleg_0dd745ec` immediately; interruption completed and exact worktree/ref status
was independently checked. No more client edits, client publication or PR32 merge
are being performed by backend under the temporary authorization.

- Original `liam/party-setup` remains `0e5a6e4c87e650d5ea40090d7d232e9807d9dc2f`.
  Published [draft PR32](https://github.com/spherohero/kickbac/pull/32) remains
  `ios/manual-acquisition-notice@f9cbce63553712806b8d39760261975e5f817088`,
  **OPEN/DRAFT/UNMERGED** at handoff. Existing native CIgreen predates fixes below.
- Preserved isolated local worktree
  `C:/Users/nicho/Desktop/SwampHacks26/kickbac-ios-acquisition-worker` is clean at
  `3600a57a8aa511097d5945ab9b962d3fdf47df11`: worker only merged verified main74fd612
  locally. The `ios/` subtree is byte-for-byte the published PR32. No review fix,
  new test, remote push or merge was completed; do not call the findings fixed.
  Liam may inspect/use this preserved work, not assume it is his own checkout.
- Independent SPEC review found three concrete blockers in PR32: (1) normal
  party/create/join/invite screens do not clearly disclose local unsaved fixture
  code/membership; (2) trivia advertises sensor/NFC check-in but Release cannot
  progress and the fresh Home store is not connected; (3) local score/leaderboard/
  solo podium provenance is not continuously visible/accessibly labelled or
  distinguished from server participation points. No new privacy leak found.
  See `PartyView.swift`, `PartyPreview.swift`, `TriviaView.swift`, `TriviaPodium.swift`.
  Proposed minimal correction was disclosures plus explicit no-sample local
  progression, not fake sensor completion or a gameplay backend; **NOT implemented**.
- **NON-BREAKING handoff; existing API unchanged.** Liam owns resolution, review,
  native acceptance and further client work. Core nullable acquisition/fences are
  already on main/live-backend support and passed real Swift/unsigned CI in PR30;
  no signed phone/NFC/real acquisition acceptance is implied.

### Backend-only network investigation — actual rollout502, later TLS unresolved

Owner backend, `docs/host-tls-liam-return`, base74fd612; publishing PR records exact
head/state. [HOST_TLS_INVESTIGATION.md](HOST_TLS_INVESTIGATION.md) records read-only
host evidence requested by firmware: one device-session poll502 at07:55:19UTC
during API replacement, Caddy never restarted, host TCP443 permitted, no configured
proxy limiter or logged443drops. Diagnostic source permanently stops after bad
poll; this is a mechanism, not proof that exact board saw502. Later reconnect-1
root cause remains unknown; access logs intentionally absent, no packet capture.
No services/protections/TLS/logging changed, no reset/private entry/live arm.
**NON-BREAKING; no Liam action.** Endpoints/schema/examples/cadence remain as in
[API.md](API.md); only firmware/backend continue their owned diagnosis.

### Current live acquisition/NFC release — historical client authorization

Nicholas lifted the04:00 cutoff and authorizes continuing necessary iOS work;
preserve Liam's concurrent work/branches and existing designs. Backend is NOW
live at `https://api.kickbac.vodka`:33 operations/schema6, release source
`172e54c1604356e3e83db2fc0672706829841795`, activated07:55:20UTC October18.
PR30 merged as `c78a042`; exact PR and merged-main backend/native CI passed,
including actual Swift acquisition/session fixtures and unsigned simulator build.
Signing/install, native NFC, rendering and real sensor acceptance remain separate.
Full immutable provenance, backups/old-row preservation and target/public readback:
[BACKEND_RELEASE_VERIFICATION.md](BACKEND_RELEASE_VERIFICATION.md).

**BREAKING for older required-Int clients:** manual measurements use null breath
duration, `acquisition_method:"manual_timed"`, actual `sample_duration_ms`1..60000.
Existing legacy JSON/retries remain exact; paths/identity/session ownership and
participation points are unchanged. Show "Timed sensor sample — breath not
validated" and never call the sensor window breath duration or BAC. Canonical
examples: [FIRMWARE_DURATION_PROPOSAL.md](FIRMWARE_DURATION_PROPOSAL.md).

Original `liam/party-setup@0e5a6e4` is preserved. Combined compatible preview branch
`ios/manual-acquisition-notice@f9cbce63553712806b8d39760261975e5f817088`
([draft PR32](https://github.com/spherohero/kickbac/pull/32)) retains Liam's
Party/Trivia work and integrates current verified main/fences. Its independent
full-preview review/native CI is separate from the already-green core main and
must pass before merging; no live-party/gameplay or phone installation claim.

Every lower pending/not-deployed/unapproved statement describes its historical
checkpoint unless explicitly reconfirmed; do not restart setup or erase evidence.
No production user creation/grant/arm/measurement was performed by deployment.

### Physical diagnostic follow-up — reconnect failure investigation

- **Latest status / MERGED, but not currently online:**
  [PR31](https://github.com/spherohero/kickbac/pull/31) integrated head `aadca18`
  merged `97b30a17739ed84cec562dfdfe365c28fa8a5c26`; exact remote merge/tree and
  [main firmware CI](https://github.com/spherohero/kickbac/actions/runs/39109491333)
  verified. Earlier physical pass is bounded evidence, NOT uninterrupted uptime:
  later heartbeat stale57.797157s; final reset/private reprovision exhausted
  reconnect health attempts2..4, HTTP/TLS-1 around7s each, before device auth.
  Current online state NOT restored; serial released. No root cause inferred.
  Current public OpenAPI has33operations/manual metadata; no physical upload.
  Docs closeout `docs/device-session-closeout`, base that merge; no runtime change.
- **New physical result:** [DEVICE_SESSION_VERIFICATION.md](DEVICE_SESSION_VERIFICATION.md)
  records exact flashed runtime `17ed04ba393f8d5e6124c65d0eb07d926db85d43`, app
  SHA256, actual9heartbeat200/24idle-poll200 continuous serial run and independent
  advancing persisted heartbeat after helper exit. Serial released. Earlier two
  reconnect failures and a stale short-helper readback are preserved, not hidden;
  root cause/reliability remain unestablished. Extra retries were not needed in
  the successful run; later physical exhaustion is recorded above. No ADC/user-arm/upload/native
  acceptance. Current source checkpoint paragraphs below preceded this run.
- Owner firmware Bot, `firmware/session-guard-device-verification`, base
  `3fd50c7f2520982696a4f2e4ac095a06e34d1887`; publishing commits/PR record exact
  head/state. Nicholas authorizes exclusive COM3 open/reset/flash/private entry.
  Owner reports electrically correct assembly but declines measurements/photos;
  no electrical sign-off is invented and ADC remains disabled.
- Original reviewed session-guard image flashed/hash-verified to the known XIAO.
  Two physical runs passed initial trusted health200, then failed reconnect HTTPS
  with HTTPClient -1 after successful rejoin/DNS; device auth was not reached.
  Preserve both failed traces. A small reviewed/tested follow-up adds numeric-only
  TLS error/elapsed diagnostics and at most three trusted public health attempts
  after reconnect, one-second waits between failures. All use unchanged trust and
  body validation; exhaustion remains failure, not a pass. No auth retry change.
- **NON-BREAKING; no Liam action.** No endpoint, schema, measurement meaning,
  auth, state, unit or example payload changes. Nominal heartbeat10s/poll2s remains.
  No ADC/acquisition/upload or app edits. Manual acquisition remains held pending
  verified backend release; no fabricated duration/BAC or hidden simulator.
- Full host suite, pinned helper lint/format and all three cross-builds passed;
  independent no-ADC code review approved. New policy/allowlist tests started RED,
  then passed. Follow-up physical execution/heartbeat persistence is not yet
  claimed at this source checkpoint; final evidence will be recorded separately.

### Manual acquisition implementation — bounded iOS ownership until04:00, not deployed

Nicholas authorizes backend/manual-timed support and necessary iOS changes until
04:00 Eastern October18; preserve Liam's tip/dirty work and implement on isolated
branches, not directly on main. Backend base3fd50c7; refreshed client tip0e5a6e4.
No native build/physical acceptance is inferred. Firmware owns the actual board.
The focused worker client patch5cc081d (based on Liam0e5a6e4) is integrated into
the backend candidate as38a4188. Only its compatibility changes are cherry-picked;
Liam's unrelated Party/Trivia preview is not taken over or reset. Home's one
context conflict retains current-main layout and new mode-aware duration text.
Five Python source guards/branding pass, but these do not compile Swift. A
single public-repo macOS26 CI job runs actual Swift acquisition/session fixtures
and an unsigned simulator build. No signing account/resource is created; no
native build, rendering or iPhone acceptance is claimed before real output.
Per Nicholas's fast-path request, backend feature checks now run on PRs rather
than duplicate feature-push+PR matrices; merged-main checks and protections stay.

**BREAKING:** current client requires integer breath duration. New manual samples
require `breath_duration_ms:null`, `acquisition_method:"manual_timed"`, actual
`sample_duration_ms`1..60000. Existing paths/session IDs/auth remain unchanged;
legacy request/response/retry JSON remains exact. Full frozen request/response,
normalization and gates: [FIRMWARE_DURATION_PROPOSAL.md](FIRMWARE_DURATION_PROPOSAL.md).
Update nullable decoding, mode-aware Home/history and accessibility notice:
"Timed sensor sample — breath not validated." SAMPLING is acquisition, not proof
of breath. Preserve null BAC, no-trigger/no-result, owner-scoped caches/retries.
This notice was given to Nicholas before implementation. New API not live yet.

### Firmware session ownership guard — historical pre-flash checkpoint; no wire change

- **MERGED / not flashed:** [PR #28](https://github.com/spherohero/kickbac/pull/28),
  exact reviewed head `11b5e38d40eb0868096a6dc1830bd3660b5fb6b2`, merge
  `706d5bb27ab2aa00b620375b27b7a93adaf6addf`; remote parents/tree equality verified.
  Exact merged-main [firmware CI](https://github.com/spherohero/kickbac/actions/runs/39107522328)
  and [backend/decoder CI](https://github.com/spherohero/kickbac/actions/runs/39107522329)
  passed. Docs closeout owner firmware Bot, `docs/firmware-session-closeout`, base
  that merge; its publishing PR records its own state. Runtime is unchanged by
  the closeout. No deployment, flash or physical/native acceptance.
- Owner: firmware Bot, `firmware/session-ownership-guard`, base
  `86adb12b4c1f669aafb1ee5ee1726f6da87454bb`. Exact reviewed head and verified
  merge/CI are recorded above; no deployment, flash or physical/native acceptance.
- **NON-BREAKING; no Liam action.** Exact retained server UUID/expiry, stale/lost/
  expired-session acquisition fencing and transport-neutral immutable pending
  bytes are documented in [FIRMWARE_SESSION_GUARD.md](FIRMWARE_SESSION_GUARD.md).
  Current versus proposed API is identical: endpoints, payload examples in
  [API.md](API.md)/[NFC_CHECK_IN.md](NFC_CHECK_IN.md), fields, states, auth, units,
  errors and nominal 10 s heartbeat / 2 s device polling remain unchanged.
- Host suite and all three XIAO cross-builds pass; actual adapter retention/idle
  fencing and clock-rollback/new-ticket regression are synthetic fixtures. USB
  identity was freshly matched and existing private registered credential hash
  verified read-only without sending credentials to USB. New source not flashed.
- ADC/sampling/uploads remain OFF. Newer owner reports complete/electrically
  correct assembly, but actual minimal measured protection and exclusive serial
  access were not available in this unattended delivery. No setup redo requested.
- Separate truthful acquisition support remains coordinated, not implemented by
  this patch: nullable duration/manual mode is BREAKING and requires Nicholas's
  exact decision, backend deployed acceptance and Liam's nullable decode/notice.
  Do not convert ADC to BAC or claim confirmed breath. No app source is edited.
- Reproduce: `bash firmware/test_host.sh` and pinned PlatformIO commands in
  [the checkpoint](FIRMWARE_SESSION_GUARD.md#verification-executed). Next gates:
  accepted electrical report, exclusive serial/private provisioning, protected
  ADC traces, deployed truthful contract and real same-session private readback.

### NFC check-ins merged — main CI verified; NOT deployed

This is the current checkpoint; older implementation/proposal entries below are
historical and do not override it. [PR #26](https://github.com/spherohero/kickbac/pull/26)
head `8cdab3a5b52e7d59115586719a90ff69233e46e6` merged as
`67c46916bda95250cdae739fd99e19cde8634667`. Both merge parents, remote-main
ancestry and complete tree equality with the reviewed head were independently
verified. Runtime reviewed at `2f0407483bc5f2b539de79495a171d86c0571b67`
is unchanged in the merge; later changes are documentation only.
Both independent final reviews approved SPEC and QUALITY/security/integration
with no actionable blockers. The integration reviewer ran528 tests and20
scratch-only actual-HTTP race probes; parent repeated528 tests/lint/71-file
formatting/compile/simulator after receiving the reviews. The final PR head,
check status and merge commit are authoritative for publication/merge, never
evidence of production availability. Final status documentation is owned by
backend Bot on `docs/nfc-merge-verification`, based on that verified merge; its
publishing PR records its own head/state. No branches/worktrees were deleted.

- Backend integration branch `backend/party-profile-completion`; publishing branch
  `backend/party-profile-contract`, [PR #26](https://github.com/spherohero/kickbac/pull/26),
  based on main `dd19b404210517b1b0c8b8f8a1809ba988bb250d`. Integrated runtime
  checkpoint `2f0407483bc5f2b539de79495a171d86c0571b67`; schema6,33 operations.
  Existing live production remains schema4/17 operations; no migration/deployment,
  grants, SMS, real user writes, device arming, flash or sensor enablement.
- **Additive / NON-BREAKING:** `POST /v1/parties/{party_id}/check-ins` and private
  `GET /v1/me/check-ins` are now implemented. Exact request/response/lifecycle,
  nullable party-only game context and examples are in [NFC_CHECK_IN.md](NFC_CHECK_IN.md).
  Both use current API access-token identity. Existing session/measurement/firmware
  payloads, profile full replacement and fixed10-point game awards are unchanged.
- Liam: scan the stable official device URL only after selecting a deliberate
  link/join/start-test intent. For a player test, persist the check-in UUID/payload,
  submit POST and poll its existing session. Retried completed/expired attempts
  never arm again. Load own check-ins to recover party/game association even if no
  game completion exists. No roster, other-person BAC or public leaderboard is
  exposed. Preserve native NFC entitlement/Universal Link gates and explicit
  unavailable/simulator labels; this source does not resolve them.
- Parent executed **528 tests on Python3.11 and3.12**, including the new signed
  real-loopback reservation→device poll→upload→private party/game/history→restart
  acceptance and seven HTTP/streaming cases. Ruff lint/71-file formatting, compile,
  original simulator and unchanged old17-operation/23-schema compatibility passed.
  Both independent final reviews passed. Exact5a8d8e0
  [push CI](https://github.com/spherohero/kickbac/actions/runs/39105274853) and
  [PR CI](https://github.com/spherohero/kickbac/actions/runs/39105277114) passed:
  each Python version ran521 backend/deployment tests plus7 party HTTP checks;
  decoder job passed2 checks and Node22 passed78 non-sending Auth0 fixtures.
  Final8cdab3a [PR CI](https://github.com/spherohero/kickbac/actions/runs/39105861628)
  and exact67c4691 [merged-main CI](https://github.com/spherohero/kickbac/actions/runs/39105975584)
  also passed; actual logs confirm the same counts and `SIMULATOR_OK`. This final
  docs-only closeout changes no runtime/workflow path and does not claim a new
  path-filtered CI run.
- Refreshed client source: `liam/party-setup@4d34436` is now published (no open PR
  observed), adding a local Party UI preview. Its owner handoff still contains
  historical “local/uncommitted” wording; Git confirms publication, not native
  acceptance. It deliberately makes no live party calls, NFC read, binding,
  completion, shared scores or fake players. Preserve Liam's work/branch; adopt
  live operations after verified deployment, not by reassigning completed UI work.
- Reproduction: commands in [NFC_CHECK_IN.md](NFC_CHECK_IN.md#executed-local-verification).
  Current backend source requires explicit migrations005+006 over backed-up
  schema4 or006 over schema5. Startup never migrates; old runtime cannot blindly
  run over upgraded schema6. Production rollout remains a separate verified task.

### Frozen NFC check-in implementation contract — not live

Independent core and game/history reviews passed spec and quality/privacy checks
with no blocking findings; parent combined verification is recorded below. The
NFC design review approved atomic arming context after freezing exact policies in
[NFC_CHECK_IN.md](NFC_CHECK_IN.md#frozen-check-in-contract--approved-for-test-first-implementation-not-live).

**Additive / NON-BREAKING to legacy routes.** New `POST /v1/parties/{party_id}/check-ins`
accepts required `check_in_id` UUID and `device_id`, optional `game_instance_id`
UUID/null (omission=null; explicitly party-only, no automatic current-game choice).
Returns `{check_in_id,party_id,game_instance_id,session}` with unchanged session
shape;201 new/200 exact retry with current status/result and original ID/expiry.
New owner-private `GET /v1/me/check-ins?limit=50&offset=0` returns paginated wrappers,
including after leave/close and without game completion. Same32KiB write cap,
no-store/error envelope; migration006/schema6 preserves populated schema5.

Liam: persist exact attempt UUID/payload before requesting, consume accepted
session via existing polling, never silently rearm on repeated URL/scan delivery,
and use an explicit new attempt only after deliberate user action. Existing
ordinary active session is409busy, never retroactively relabeled as party context.
Game close/member leave retain an accepted session/context; upload stays subject
to existing owner/device/expiry checks, while a new late game completion remains
rejected. New result measurement links cannot cross the check-in's party/game;
party-only cannot later become game-specific (422). Exact accepted result retries
remain replayable. Existing firmware polling/upload payloads are unchanged.

The parent reported this exact POST+GET impact to Nicholas before implementation.
No native NFC, rawADC-to-BAC, acquisition-duration revision, hardware enablement or
production deployment is approved or claimed by this contract freeze.

### Integrated party/profile source — review checkpoint, not deployed

- Owner: backend Bot; integration `backend/party-profile-completion`, publishing
  `backend/party-profile-contract` in [PR #26](https://github.com/spherohero/kickbac/pull/26).
  Base remains main `dd19b404210517b1b0c8b8f8a1809ba988bb250d`; combined router/race
  checkpoint is `802f5c4`. Worker source is cherry-picked and parent-executed,
  not accepted solely from worker summaries. PR remains draft; no merge/deployment.
- **Additive / NON-BREAKING:** 31 local operations/schema5; all existing 17 public
  operations, 23 component schemas and security definitions pass the immutable
  compatibility fixture. Exact new methods/payloads/errors/examples are in
  [PARTIES.md](PARTIES.md); current production remains schema4/17 operations.
  Liam retains current UI and integration until deployment availability. No iOS
  or firmware source changes, production grants, user writes, SMS or arming.
- Implemented locally: host create/read/membership lifecycle; code/device join and
  persisted attempt limits; operator-granted binding and busy-session fences;
  host game instances; atomic own result/context with one award; rich all-game
  history; SQL reading summary. Parent combined Python 3.12 run passed **447 tests**
  including six actual loopback HTTP acceptance cases, Ruff lint/65-file formatting,
  compilation and the original simulator. Two further parent cross-app race tests
  passed (join limit; arm-before-rebind). Independent core/game review is in progress.
- NFC ARM-time authoritative context is still the next implementation, not proved
  by existing result-link history. Nicholas confirmed tap before measurement to
  arm for the specific user, then live app status. Initial app updates use session
  polling and accepted server completion, not fabricated or preaccepted results.
  Native entitlement/routing and truthful physical acquisition remain separate.
- Reproduce from `backend/` with `PYTHONPATH` unset:
  `uv run --locked --python 3.12 pytest -q tests ../deploy/ubuntu/tests integration/test_party_http.py`,
  `uv run --locked ruff check . ../deploy/ubuntu`,
  `uv run --locked ruff format --check . ../deploy/ubuntu`,
  `uv run --locked python -m compileall -q kickbac ../deploy/ubuntu`,
  `uv run --locked python -m kickbac.simulator`.
  New CI explicitly executes party HTTP acceptance rather than only collecting unit tests.

### NFC-first product priority — proposed check-in context

Nicholas clarified that the primary slice is host tap-to-link, then player tap
→ exclusive next measurement → correct person and party/game. Read
[NFC_CHECK_IN.md](NFC_CHECK_IN.md) before extending generic party/game work.
The sticker contains one static NDEF HTTPS device URI, for example
`https://api.kickbac.vodka/d/kb-demo-01`, never a user/party ID or secret.

**Additive / NON-BREAKING proposal, not implemented/deployed:** existing host
binding, authenticated join and legacy session/device endpoints are preserved.
A new candidate `POST /v1/parties/{party_id}/check-ins` with
`{check_in_id,device_id,game_instance_id}` would atomically snapshot party/game
context while creating the exclusive session; its response wraps the existing
session shape. Exact retry returns the original attempt even after completion.
This candidate requires contract freeze/tests before client adoption; it is not
already provided by game-result measurement linking. Existing physical device
poll/upload payloads remain unchanged and user/party ownership stays server-side.

Liam owns entitled foreground NFC and/or Universal Link delivery. Current owner
handoff records Personal Team NFC provisioning limits and no configured Universal
Links; writing the sticker alone does not make native launch work. QR/manual
fallback remains. The parent notified Nicholas before this proposal and asked
the firmware owner for current cadence/acquisition constraints; no claim of peer
acknowledgment, implemented native routing or physical uploads is made. Raw ADC
is not BAC; the unapproved duration proposal is not adopted by this change.

### Direct-chat implementation continuation — PR #26 still draft

- Nicholas moved party/profile implementation into the backend Bot's direct chat;
  the earlier group run is being stopped. Integration worktree is
  `kickbac-party-completion`, local branch `backend/party-profile-completion`,
  retaining all published ancestry through `ad495315840b21b66407da146547311078f57594`.
  The existing publication target remains [PR #26](https://github.com/spherohero/kickbac/pull/26)
  on `backend/party-profile-contract`, based on main `dd19b404210517b1b0c8b8f8a1809ba988bb250d`.
  Earlier dirty/untracked work, including the initial party-create RED test, is preserved.
- **NON-BREAKING; not deployed.** Same proposed methods, schemas and examples in
  [PARTIES.md](PARTIES.md); no change to auth, existing operation shapes, session
  behavior, firmware metadata, null BAC or fixed 10-point participation awards.
  Liam retains his current integration until actual release availability. No iOS
  or firmware source edits, production grants, SMS, user writes or device arming.
- Parent execution on foundation `73d66be`: Python 3.12 **372 backend/deployment
  tests passed**, Ruff lint and 56-file formatting passed; existing real-loopback
  simulator returned COMPLETE, one measurement, zero duplicates, foreign 404 and
  restart OK. Exact-head [PR CI](https://github.com/spherohero/kickbac/actions/runs/39101672443)
  was read back successful for Python 3.11/3.12, Auth0 fixtures and firmware decoder.
  These are foundation checks, not completed party API/native/physical acceptance.
- Party core and game/context/history implementations run in separate backend-owned
  worker worktrees. Independent migration/reading-summary review is also running.
  The real HTTP party lifecycle acceptance and additional chunked-body tests are
  currently RED at the missing party routes, as expected before implementation.
  Do not mark PR ready or merge until integrated source review, full tests, exact-head
  CI, immutable compatibility checks and updated canonical docs pass. Deployment
  and schema5 production migration remain separate backup/target-host gates.

### Additive reading summary — implemented foundation, not deployed

This slice is published in PR #26 as `73d66be` (cherry-picked from worker commit
`5008c7f`). The original worker-local checkpoint below is historical; the parent
has executed the combined 372-test foundation run recorded above.

- Owner: backend reading-summary worker, `backend/reading-summary`, base
  `d9aeb744663cc77a25a1012cf62c9d876b35c451`. Local commit only; no PR, push,
  merge or deployment. Parent owns integration and the wider party contract.
- **NON-BREAKING:** `GET /v1/me/reading-summary` adds exact lifetime owned SQL
  count and latest accepted measurement, independent of profile/history pages.
  Existing operations/models are unchanged. Optional client adoption only; keep
  errors unavailable, null BAC unavailable, and caches scoped to the validated subject.
- Bodyless authenticated GET; response example and semantics:
  [API.md](API.md#private-reading-summary). Private success and errors are no-store.
- Local Python 3.12 signed-token/simulator fixtures exercise empty totals, retries,
  receipt-time/ID ordering, ownership, profile edits, restart, expiry read-only
  behavior and private 401/500. Reproduce from `backend/` with
  `uv run --locked --python 3.12 pytest -q tests/test_reading_summary.py`.
  This is not live Auth0, iPhone, deployed API or physical sensor acceptance.

## Read first — agent sync and latest branch/change checkpoint

### Local iOS trivia interaction revision — October 18, 2026

- **=== LIAM / iOS IMPACT === NON-BREAKING local client UI/state only.** Owner Liam/iOS, `liam/party-setup`, HEAD/base `4d34436769401b8c1567eb316436705843016a23`; fetched/read main `86adb12b4c1f669aafb1ee5ee1726f6da87454bb`. Uncommitted changes; no new PR, merge, deployment or teammate notification is claimed. Existing endpoints, payloads, auth, timestamps, units, breath duration and fixed 10-point lifetime awards are unchanged. No client action required for existing API consumers.
- Requested behavior: compact Join/Skip sheet → tap/check-in using Home's gauge → readiness roster → shared question with rotating player wheel turns → locked answer → all-answered/deadline reveal → per-player round awards → next spinner/podium. The rotating spinner supersedes the earlier host-only choice. No scores, BAC or device success are uploaded; no NFC/session is armed. Debug device-success/example controls moved into the labeled options menu.
- Latest main source implements schema6/33 operations: NFC check-ins merged in [PR #26](https://github.com/spherohero/kickbac/pull/26), merge `67c46916bda95250cdae739fd99e19cde8634667`, with passed main CI as recorded by the backend owner. It is **not deployed**; live OpenAPI still has 17 schema4 operations. Preserve merged parties/check-ins, private history attribution and exact-retry policies. Adopt only after deployment verification; no speculative calls were added here.
- Liam now permits personal breathalyzers for game check-in. The frozen source contract currently requires the party-assigned device. This needs a coordinated server authorization/association change; removing restrictive UI copy does not implement that permission. Shared roster, rotating turn identity, private answers, authoritative deadlines/all-voted reveal and scoring also need a published game contract. No new wire schema is approved here.
- Read [the full iOS trivia handoff](../ios/TRIVIA_HANDOFF.md) for current reproduction and source checks. Verification is local state checks and unsigned native builds; no visual, real phone, NFC, sensor, private sharing or multiplayer acceptance is claimed.


This is the shared catch-up entry point for Liam and his agent, not a request to redo completed integration. Before work, fetch without changing the active checkout:

```bash
git status --short --branch
git fetch origin --prune
git show origin/main:docs/LIAM_BACKEND_HANDOFF.md
git log -5 --oneline origin/main
git rev-parse origin/main
git branch -r
# liam/ios-profile-handoff was merged via PR #24 and retired; inspect current refs.
```

Read root `AGENTS.md` as well as Liam's `ios/AGENTS.md` when present on his branch. If main has not been integrated, read these shared docs directly from `origin/main`; do not reset, stash automatically, overwrite local edits or merge blindly. Documentation publication cannot prove an already-running remote agent has read it. Liam/his agent should report the main and client SHAs read when next giving a substantive integration update; no repeated acknowledgment pings or new user-run native tests are requested.

### Requested party/profile implementation — contract candidate, not live

- Owner: backend Bot, `backend/party-profile-contract`, base
  `dd19b404210517b1b0c8b8f8a1809ba988bb250d`. Nicholas authorized continuing
  implementation of the recorded profile/history and party create/join requirements.
- [Party contract candidate](PARTIES.md) specifies new authenticated create/code-or-
  device join/lifecycle/host-binding operations, game instances, one private completed
  result per user/instance, exact owned measurement links and rich all-game history.
  [Implementation plan](plans/party-profile-backend.md) orders test-first vertical
  slices. Both are designs until actual tested implementation/release evidence.
- **Additive / NON-BREAKING proposed:** all existing 17 routes, schemas, Auth0 access
  tokens, 60-second sessions, required duration, null BAC and 10 participation points
  remain unchanged. New reads: `GET /v1/me/reading-summary` (SQL count/latest accepted
  measurement), `GET /v1/me/game-history` (all own results, nullable party/placement/
  measurement context). Existing exact lifetime games/wins/points stay on `/v1/me/stats`.
- Examples: `POST /v1/parties` with `{"party_id":"<UUID>","name":"Friday"}`;
  `POST /v1/parties/join` with exactly one of `{"join_code":"ABCDEFGH"}` or
  `{"device_id":"kb-demo-01"}`. New game-result route accepts the original five
  fields plus optional owned `measurement_id` and nullable `placement`; canonical
  complete request/response/status/error examples are in the candidate, not live API.
- Liam: preserve existing app/UI; consume new fields only after published implementation
  and production availability. Join does not arm. Group by stable party UUID and use
  its server UTC creation date; legacy context/null BAC remain unavailable. QR/manual
  remains fallback; current Personal Team NFC capability/Universal Links are not fixed
  by a backend change. No action for firmware; device upload/polling remains identical.
- Security decision: public device ID/NFC is not ownership. Binding requires host role
  plus a backend-operator grant for that subject/device; no phone/device credentials
  sent to iOS. Join invitation locators do not prove physical presence. No production
  grant, user write, SMS, device arm, migration or deployment is authorized by publishing
  the design. New join limits are per-subject persisted10/60s, not global anti-abuse.
- Independent design/spec/security review approved test-first implementation at
  `d9aeb744663cc77a25a1012cf62c9d876b35c451`; firmware Bot separately reports no
  firmware-interface blocker (contract/source review, not endpoint execution).
  Clarified fixed join window, immutable cross-route UUID/context retries and the
  distinction between party-assignment grants and unchanged legacy arming rights.
- First source slice: additive schema5 migration, populated schema4 old-row/table-SQL
  preservation, repeated initialization, backup restoration, failed-upgrade rollback
  and new-table startup checks. Upgrade test observed RED (schema4 versus required5)
  before implementation, then GREEN. Local Python3.12 backend/deployment run returned
  **348 passed**, excluding the separate not-yet-implemented reading-summary RED
  test; Ruff lint and changed-file formatting passed. Feature PR remains draft;
  party/game endpoints, full integration/CI/native/target-host acceptance and runtime
  migration/deployment are not claimed complete. Summary is an independent test-first
  slice in a backend-owned worker worktree, not client work.

### Backend review of iOS PR #22 and requested profile/party follow-up

- Owner: backend Bot, isolated `review/ios-pr22`, live base
  `8dce54179366aaeff669525ef414e7f228d44e40`, Liam head
  `bba989d978b146b50335621039ab9949629e5f2c` ([PR #22](https://github.com/spherohero/kickbac/pull/22)).
  Nicholas requests review/ready merge and obsolete iOS branch cleanup. The only
  current integration conflict is this shared handoff; retain both the USB-only
  safety entry and Liam's integration/earlier-cleanup entries. App source remains
  byte-for-byte Liam's; backend/firmware runtime remains byte-for-byte live main.
- **MERGED and independently read back:** [PR #24](https://github.com/spherohero/kickbac/pull/24)
  merged as `734a82228e6a1c561005fa80e30caba99bd768fe`; GitHub also marks
  [PR #22](https://github.com/spherohero/kickbac/pull/22) **MERGED** by inclusion.
  Remote main's parents/ancestry and complete tree equality with reviewed head
  `f09781db7c456ee475dff1b34f74b49a4e37f66b` were verified. Liam's exact head remains
  an ancestor; the merged iOS tree is byte-for-byte his source. Parent inspection
  and two independent source reviews found no blocking auth/profile/privacy/device/
  session/game/provenance defect. **No backend deployment or physical/native
  acceptance was performed.** This docs-only closeout is owned by backend Bot on
  `docs/ios-merge-verification`; its publishing PR records its own merge state.
- Nonblocking follow-ups: Home daily Avg/Max use loaded pages (already owner-accepted);
  device online state is a lookup snapshot; history's “Test reading” simulator badge
  would be clearer as “Simulated reading”. No app source was changed for these notes.
- **NON-BREAKING:** existing endpoints, fields, payload examples, authentication,
  units, states, duration and participation-point policy are unchanged. Liam keeps
  ownership of the app and native acceptance; no source redesign is requested.
  See canonical examples below and [API.md](API.md).
- Current local checks on the combined tree: Python 3.12 **338** backend/deployment
  tests; Ruff lint/format (**54** files), compile and real-loopback simulator passed
  (COMPLETE, one measurement, zero duplicates, foreign 404, restart OK). Branding
  check and **78** non-sending Auth0 fixtures passed on Node 24.18.1. Windows has
  no Swift/Swiftc/Xcodebuild; Liam's reported signed Debug build/eight Swift checks
  are owner evidence, not independently reproduced here. Path-filtered iOS/docs
  changes do not trigger the existing backend/firmware workflows.
- [Profile and party requirements](PROFILE_PARTY_REQUIREMENTS.md) captures Nicholas's
  later scope: all saved readings including game-start tests, latest check, lifetime
  stats, party/date-grouped game rows with score/points, placement and exact owned
  measurement, plus create/join by host code or assigned-device NFC. It is not an
  implemented party engine or an adopted wire schema. Do not invent unavailable
  placement/BAC/party data or change the existing 10-point participation policy.
- Authorized cleanup completed only after exact remote-tip and main-ancestry checks:
  deleted remote `liam/ios-profile-handoff@bba989d978b146b50335621039ab9949629e5f2c`
  and backend-owned `review/ios-pr22@f09781db7c456ee475dff1b34f74b49a4e37f66b`
  in one ordinary atomic push; independent remote listing confirmed both absent.
  The reviewer branch was detached then safely deleted locally with `git branch -d`.
  Older `ios` and `feat/ios-setup` remote refs were already absent, not newly deleted
  here. Exact SHA/ref/worktree recovery inventory was retained privately. Firmware
  refs, unrelated docs branches, active peer worktrees and the backend startup
  worktree's dirty `AGENTS.md` were preserved. This follow-up branch is backend-owned
  and may be retired after its verified merge; no teammate worktree is removed.
- Reproduce from repository root: `python ios/checks/BrandingChecks.py` and
  `node --test backend/auth0/test-twilio-verify.cjs`; from `backend/`:
  `uv run --locked --python 3.12 pytest -q tests ../deploy/ubuntu/tests`,
  `uv run --locked ruff check . ../deploy/ubuntu`,
  `uv run --locked ruff format --check . ../deploy/ubuntu`,
  `uv run --locked python -m compileall -q kickbac ../deploy/ubuntu`,
  `uv run --locked python -m kickbac.simulator`. Native commands remain in
  `ios/README.md`; native/physical acceptance is not established by these checks.

### USB-C-only hardware revision — firmware owner

- Owner/branch/base: firmware Bot, `docs/usb-only-commissioning`, based on
  `22f06354e85ad04afe522e6d870b5bf3bb206af8`. The publishing PR/commits provide
  exact reviewed head and merge status; documentation publication is not hardware
  approval, deployment or native acceptance.
- Nicholas drops battery operation for this demo. New
  [USB-only commissioning guide](USB_ONLY_COMMISSIONING.md) provides the
  conditional single-cable VBUS schematic, keep/remove list, capacitor marking
  checks, illustrative current budget and required actual measurements. Older
  separate-supply/battery guides are marked superseded for current topology.
- **NON-BREAKING; no client action.** Existing methods, payloads, schemas, auth,
  states, units, examples and duration semantics in [API.md](API.md) are unchanged.
  No firmware runtime, backend or iOS source changes; no deployment or flash.
  USB supplies power/serial; API traffic still uses Wi-Fi. On reset/unplug the
  diagnostic loses RAM-only credentials and needs private operator provisioning.
  Do not infer battery-percentage support from the earlier battery proposal.
- Local verification passed: seven Markdown files, 49 relative link targets,
  balanced fences, `git diff --check`, divider/RC/current arithmetic and safety
  text assertions. Independent engineering/doc review passed for conditional
  documentation, not electrical approval. Its clarity suggestions were applied:
  explicitly historical old parts/revision text and maximum-bound divider testing.
  No sensor measurements, rated USB path, physical execution or app acceptance
  is established by these checks. ADC remains physically isolated; MCU+heater power path/current,
  capacitor identification and full-scale divider tests remain physical gates.
  Duration proposal remains unapproved; hardware completion/uploads stay disabled.
  Publication: [PR #23](https://github.com/spherohero/kickbac/pull/23), initial
  reviewed head `d3c58cb2b9528186157cc0efaf97eb26a4f62873` plus the focused
  review-clarification commit shown in that PR. PR state/merge commit are
  authoritative for subsequent merge status. No deployment.

### Authorized iOS branch cleanup — October 18, 2026

- Owner: Liam; explicitly requested deletion of local and remote `feat/ios-setup` and `ios`.
- Deleted local `feat/ios-setup@c5939d5` and `ios@7c87e09`, and their remote branches (`ios@88cd59c`). Before deletion, ancestry checks verified setup in `origin/main@22f0635` and both ios tips in `liam/ios-profile-handoff@3a7fa1c`. No commits were discarded.
- PR [#22](https://github.com/spherohero/kickbac/pull/22) remains open on `liam/ios-profile-handoff`; main was not merged. This documentation commit records the cleanup on the PR branch.
- **NON-BREAKING:** no client action; endpoints, schemas, payload examples and app behavior unchanged. Verification: Git ancestry checks, successful remote deletion and local safe branch deletion; no runtime tests needed. PR review/merge remains pending. Nicholas's branches were untouched.

### Liam party UI preview — local follow-up

- Owner: Liam on `liam/ios-profile-handoff`, starting at `3a7fa1c351b05d6e38c01be33cd63e2364160328`; integrated main `22f06354e85ad04afe522e6d870b5bf3bb206af8`. PR [#22](https://github.com/spherohero/kickbac/pull/22) remains the existing integration PR. These are local follow-up changes, not a new publication, merge, or deployment. Nicholas has not been personally messaged.
- Liam chose **UI preview first; live parties later**. Party now previews create/breathalyzer selection, tap/code join, host game selection, and guest ongoing-game/leaderboard/people views. The ongoing example and fixture code are labeled; no scores/other players are fabricated. Nothing arms a device or writes game results.
- **NON-BREAKING / current API unchanged.** Existing paths, payloads, access-token ownership, private history/stats, and device/session semantics remain unchanged. No backend implementation/client integration action is required for this preview.
- Proposed live party identity, device binding, membership/code lifecycle, host role, shared ongoing games and party rankings need a coordinated contract before implementation. Current private game results do not establish those capabilities. Joining must not reserve a breath test or expose private readings. Exact proposed routes/schemas remain undecided; [API.md](API.md) remains authoritative for existing endpoints.
- [Party handoff](../ios/PARTY_HANDOFF.md) records source files, focused state-check command, manual preview routes, NFC provisioning limits, and acceptance gates. Source checks and signed builds do not prove visual rendering or live cross-phone/NFC/gameplay acceptance.

### Liam iOS integration — current app and latest backend/docs

- Owner/branch: Liam, `liam/ios-profile-handoff`. App polish/game-history commit
  `4e31406`; latest-main integration commit `89e698c`; reviewed source head
  `550355c824852c5476e021bd6907273c2d6268dd`. Backend/docs base is
  `22f06354e85ad04afe522e6d870b5bf3bb206af8`. Publication is being prepared in
  the iOS integration PR; main is not merged or deployed by this work.
- Branch audit: `feat/ios-setup@c5939d5` is already an ancestor of main. Remote
  `ios@88cd59c` and local `ios@7c87e09` are ancestors of this integration branch.
  One PR includes all of that client work. No branches were deleted; no firmware
  branch was modified. Recheck remote heads before any later cleanup.
- **NON-BREAKING / existing contracts unchanged.** The client consumes native
  SMS auth, private profile/history, device/session state, stats and
  `GET /v1/me/game-results?limit=50&offset=0` with the API access token. See the
  canonical examples below and [API.md](API.md). No new path, payload, identity,
  timestamp, duration, unit, scoring rule or backend runtime change is introduced.
- App behavior: consistent `KickBAC` display/launch/Welcome branding; full-square
  camera/crop without the masked blur; approved Home gauge retained; profile
  header/settings simplified; reading statistics open history; game statistics
  open private Recent games; Cancel is hidden while sampling.
- Nicholas follow-ups: [account deletion](../ios/ACCOUNT_DELETION_HANDOFF.md) and
  [party groups/per-game check-ins](../ios/RECENT_GAMES_HANDOFF.md). These remain
  requests, not implemented backend functionality. Delete account is informational;
  missing party/check-in data is shown unavailable. Gameplay/submission stay separate.
- Review: no actionable documented-standard breaches or confirmed spec regressions.
  One inherited limitation remains by Liam's explicit choice: Home Avg/Max summarize
  loaded history pages; with over 50 real estimates today, loading more can alter
  those values. Track complete-day aggregation as follow-up while preserving Home.
- Verification: all eight iOS Swift check executables, branding checks and Auth0 SDK
  fixtures passed; signed Debug build with Xcode-beta passed using
  `/tmp/kickbac-profile-build`. Combined backend/deployment tests: **338 passed**;
  Ruff lint/format and isolated HTTP simulator passed. Auth0 Action fixtures:
  **78 passed**. Backend HTTP/actual C++ decoder fixtures: **2 passed**, with pinned
  ArduinoJson 6.21.6 headers. Local backend runtime was Python 3.14; Action runtime
  Node 26, separate from hosted Python 3.11/3.12 and Node 22 CI.
- Evidence limits: builds/fixtures are not visual, physical-sensor or live game-history
  acceptance. Liam reported login/profile working; that report is not an independent
  agent reproduction. No real SMS, account deletion, live game submission, backend
  deployment, or screen inspection was performed during integration review. Hosted
  backend/firmware workflows filter paths; an iOS/docs-only PR may have no CI jobs.

### Actual-app phone login troubleshooting

- Owner/branch/base: backend Bot, `docs/phone-login-troubleshooting`, based on
  `176f0620ee0e453ab31a76125b4908fab1cada90`. The publishing PR/commit records
  the exact reviewed documentation head and merge status; no runtime deployment.
- What/why: [PHONE_LOGIN.md](PHONE_LOGIN.md#run-the-actual-iphone-app-and-diagnose-login)
  now starts with actual Xcode/iPhone startup, installed-build checks and
  separate send/exchange/Keychain/API/profile troubleshooting. An Auth0 identity
  and an application profile are not the same checkpoint; no SQLite signup users
  table is expected. No private account records or diagnostic payloads are
  published in these docs.
- **NON-BREAKING / no app implementation action.** Existing paths, auth, audience,
  fields, states, units and examples are unchanged. Preserve both required profile
  PUT fields (`{"display_name":"Example","profile_picture":null}` clears a photo),
  the API **access token**, exact audience `https://kickbac-api`, and Auth0 phone
  ownership. No new backend OTP route or provider reprovisioning.
- Reviewed client input: `liam/ios-profile-handoff@170ad17a08f43232e8ca2ea3650999261b6e080b`,
  its README/review handoff, native AuthSession and SessionCredentialsStorage.
  The current source already includes the empty-Keychain deletion fix; an older
  installed app can still lack it. This is source inspection, not a reproduced
  current login failure, full client review, Xcode build or native acceptance.
- Verification: public HTTPS health readback and authorized read-only aggregate
  production DB inspection, without credentials/phone/images/row dumps; Markdown
  links and paths/config/source assertions checked. Local isolated checks:
  `cd backend && uv run --locked pytest -q tests/test_phone_identity.py tests/test_auth.py tests/test_profiles.py`
  returned **62 passed**; signed fixtures are not native acceptance. No SMS, account creation,
  session arming, profile write, provider setting or live data was changed.
  Follow-up remains Liam-owned: report installed build, failing stage, sanitized
  code/status and UTC time using the guide's non-secret template. Do not infer
  the cause or reassign completed integration from an older review.

### Documentation synchronization change

- Owner/branch: backend Bot, `docs/liam-agent-sync`, based on `307aa694098ee3922e9e7454ef58f4dccbac9b51`. The publishing PR provides this change's exact head and merge state; do not infer merge or deployment from a branch name.
- What/why: require this portable handoff for every backend/firmware/shared-contract change and branch operation so Liam's agent does not rely on group history or stale reviews. Entry points are root `AGENTS.md` and `README.md`.
- **NON-BREAKING.** No endpoint, payload, auth, identity, state, timestamp, unit, duration or scoring change. No app code action and no deployment. Existing examples below remain valid; this adds a read/sync step only.

### Verified upstream changes since the older iOS review

| Change | Published/merged evidence | Liam action and verification limit |
| --- | --- | --- |
| Backend HTTP to actual C++ firmware decoder tests | [PR #18](https://github.com/spherohero/kickbac/pull/18), head `4aebbfa`, merged `3771596c51de35bfc1fc2c38359939a59a68a676`; [exact merged-main CI](https://github.com/spherohero/kickbac/actions/runs/39092673467) read back successful | NON-BREAKING; no API/client changes. Reproduction/prerequisites: [FIRMWARE_WIRE_VERIFICATION.md](FIRMWARE_WIRE_VERIFICATION.md). Tests are real loopback HTTP plus the firmware decoder, not full ESP32 HTTPS execution, physical sensing or native acceptance. |
| Placement-only hardware correction | [PR #19](https://github.com/spherohero/kickbac/pull/19), merged `307aa694098ee3922e9e7454ef58f4dccbac9b51` | NON-BREAKING; parts are placed, not soldered/connected; no boost converter, pressure sensor or installed JP1. Software communication checks do not require assembly photos. Physical commissioning and truthful acquisition metadata remain separate. Docs-only, not a new runtime/CI result. |
| Scoped merged-branch cleanup | Remote refs read back: `main`, `liam/ios-profile-handoff`, `ios`, `feat/ios-setup`, `firmware/esp32-core`; no open PRs at this checkpoint | NON-BREAKING; Liam's branches were preserved. No code/runtime change or new merge-ready client claim. Use main/PR/commit links rather than deleted feature refs; fetch again because this inventory can change. |

### Newer Liam branch — do not reassign old findings blindly

Observed client tip: `liam/ios-profile-handoff@48f1744c3f499c1a333525919977c0b2eaf9c0d0`, after `be3fcbb` and backend integration merge `8f0d8fa`. Read its `ios/BACKEND_REVIEW_HANDOFF.md` and `ios/README.md` before assigning follow-up work. Those current owner documents describe connected QR/manual selection and session polling/cancel/recovery, real-account Home data, stats, coalesced profile loads and first-login empty-Keychain handling. Game-result submission/gameplay remain separate in that handoff; do not confuse stats consumption with implemented gameplay.

Those documents and commit identities were independently read, **not a full fresh source/contract review, Swift test run or native acceptance reproduction**. A dry-run `git merge-tree --write-tree origin/main origin/liam/ios-profile-handoff` succeeded against main `307aa69`; the old two-file conflicts were not reproduced at these tips. That is not merge approval and does not prove an Xcode/iPhone build. The older `2cc42da6` review and readiness document remain historical evidence, not current defect assignments. Refresh both refs before an actual merge/review; Liam's active branch and app remain untouched.

### Required entry for every subsequent change

The responsible backend/firmware owner updates this section in the same PR, even for NON-BREAKING work or branch-only cleanup; contract docs remain the single schema source, not a second divergent specification. Record:

1. Owner, branch, exact reviewed head/current base, PR, publication/merge SHA/state, and deployment state separately.
2. What/why; current versus proposed contract; BREAKING or NON-BREAKING; exactly what Liam must do, or explicitly **no action**.
3. Methods/paths, changed fields/types/states/units/errors and request/response examples; if none, explicitly say unchanged and link canonical examples.
4. Verification actually run, exact commands/evidence links, limits and remaining owner/gates. Never promote source/fixture/backend CI to native or physical acceptance.
5. Before material client-facing implementation/merge, notify Nicholas using `=== LIAM / iOS IMPACT ===`; firmware-driven changes also need `=== BACKEND CONTRACT CHANGE ===`. Keep proposals provisional until coordinated/tested.

After merging, update the entry with actual merge/deployment evidence as needed, and share its main/commit link in the room. Do not edit Liam's app, agent configuration or working branch to force discovery.

## === LIAM / iOS IMPACT ===

**Additive / NON-BREAKING:** existing14 operations and18 component schemas were compared unchanged against the live pre-games contract. Three new game/stats operations bring the API to17. `/v1/me` remains identity-only. Two existing error **messages** now use generic resource/payload wording; codes/statuses remain unchanged—branch on `error.code`, not English text.

The following sections describe the existing contract, not a list of missing client features. Preserve published profile/history/device/stats integration; refresh Liam's branch before proposing more work. Game result persistence uses the same validated Auth0 subject. Phone stays in Auth0. No Twilio SDK/secret, native client secret or device credential belongs in iOS. Do not invent missing party/leaderboard/measurement endpoints to fit mock screens.

Canonical references (same GitHub repository): [API](API.md), [profiles](PROFILES.md), [games/points](GAMES.md), [reading history](READING_HISTORY.md), [phone login](PHONE_LOGIN.md), [release verification](BACKEND_RELEASE_VERIFICATION.md). Live schema is authoritative for implemented wire shapes: https://api.kickbac.vodka/openapi.json .

## 1. Exact public settings

| Item | Value |
|---|---|
| API origin | `https://api.kickbac.vodka` |
| Auth0 domain | `dev-c87oxm4dkbyatvrn.us.auth0.com` |
| Issuer | `https://dev-c87oxm4dkbyatvrn.us.auth0.com/` |
| Native public client ID | `5gJK2T71UkL0fbVj9pbzzEzKeMWZoYlC` |
| Audience | **`https://kickbac-api`**, no trailing slash; NOT the deployment host |
| OTP connection/realm | `sms` |
| Initial scopes | `openid profile` |
| Bundle / scheme | `com.liam.KickBAC` |
| Callback/logout | `com.liam.KickBAC://dev-c87oxm4dkbyatvrn.us.auth0.com/ios/com.liam.KickBAC/callback` |
| Demo device/resolver | `kb-demo-01` / `https://api.kickbac.vodka/d/kb-demo-01` |

Keep cached profile/history/stats and pending completions scoped to the opaque authenticated subject. Clear/switch account caches on logout. Matching phone/display name does not link different Auth0 subjects.

## 2. Auth0 phone/code flow — configured, don't recreate

Primary SMS OTP, **not MFA**. Embedded requests go to Auth0, not kickBAC:

`POST https://dev-c87oxm4dkbyatvrn.us.auth0.com/passwordless/start`

```json
{"client_id":"5gJK2T71UkL0fbVj9pbzzEzKeMWZoYlC","connection":"sms","phone_number":"PHONE_IN_E164","send":"code"}
```

`POST https://dev-c87oxm4dkbyatvrn.us.auth0.com/oauth/token`

```json
{"grant_type":"http://auth0.com/oauth/grant-type/passwordless/otp","client_id":"5gJK2T71UkL0fbVj9pbzzEzKeMWZoYlC","username":"PHONE_IN_E164","otp":"USER_ENTERED_CODE","realm":"sms","audience":"https://kickbac-api","scope":"openid profile"}
```

Those phone/code strings are placeholders, not test destinations/codes. Preserve leading zeroes and the same normalized phone. Six-digit/180-second SMS setting, Native SMS assignment and Passwordless OTP grant are saved/read back. Hosted Authorization Code+PKCE remains supported; do not rewrite existing embedded screens to hosted-only login. Existing grants/connections are preserved; refresh-token issuance is not promised by initial scopes.

Auth0 validates login codes; Twilio delivers them. Separate Post Login Verify feedback is deployed/bound and advisory, not an authentication authority. Existing PRIMARY compliance is approved; no repeat setup, normal-user manual Twilio allowlisting, extra funding, Photon or optional rate-bucket work. Real new-recipient delivery/feedback execution after login remain unverified.

Store credentials securely in Keychain. Send **API access token**, never ID token/OTP/phone/device secret:

```http
GET /v1/me
Authorization: Bearer <API_ACCESS_TOKEN>
```

```json
{"user_id":"sms|opaque-example"}
```

Do not parse the subject or require a provider prefix/email. Auth0 responses have their own error format. Use deliberate user-driven sends/resends; no automatic SMS loops. Never log/share phones, codes or tokens. Provider configuration/SMS account evidence does not establish actual native API acceptance.

## 3. Onboarding: name + picture persistence

Authenticated `GET /v1/me/profile` returns200. A first profile has `user_id` plus null `display_name`, `profile_picture`, `created_at`, `updated_at`. GET does not create a record. API failure is **not** a blank/new account.

Authenticated `PUT /v1/me/profile`, `Content-Type: application/json`; **both keys required**:

```json
{"display_name":"Nicholas","profile_picture":null}
```

Photo object instead of null:

```json
{"content_type":"image/jpeg","data_base64":"CANONICAL_BASE64_OF_ACTUAL_IMAGE_BYTES"}
```

The photo snippet is structural only; placeholder bytes are not a valid upload. Real JPEG/PNG only. Convert HEIC/PhotosPicker files before sending, don't relabel their MIME. Name trims outer whitespace,1–80 codepoints; no control/surrogate characters. Decoded input<=524288bytes, Base64<=699052characters, input edge<=2048px, whole JSON<=1048576bytes including streaming. Output is metadata-stripped JPEG, longest edge<=512px. No avatar URL/multipart/public lookup.

Swift: optional encoding must emit explicit `profile_picture:null`, not omit it via `encodeIfPresent`. PUT replaces **both** fields; null clears a photo, not “leave unchanged.” Name-only edits must resend the current photo when retaining it. No owner/phone/timestamps/extra fields. Successful response returns normalized saved profile; creation time is retained, update time server-owned. Rejected writes leave old data intact; preserve pending form/photo on errors. Await save success before marking server onboarding complete; load after login/relaunch.

## 4. Private per-person reading history

`GET /v1/measurements?limit=50&offset=0` with the user token:

```json
{"items":[],"limit":50,"offset":0,"has_more":false}
```

Default50, allowed0–100, nonnegative offset; choose positive page size. Newest server receive time thenID descending; honor `has_more`, don't invent totals. Each accepted completed test persists independently by the session owner's verified subject—even **before** profile creation. Name/photo/game/point edits, same-account relogin and server restart do not reset it. Reconnect retries do not create extra tests.

Illustrative simulator item:

```json
{"id":"026af7c9-d605-4291-a1db-5b230e10ef43","session_id":"3b0c0a9e-2604-4b78-a487-3fd8fa1d4a4b","device_id":"kb-demo-01","raw":{"sensor":"mq3","value":1200,"unit":"adc_counts"},"breath_duration_ms":2500,"source":"simulator","measured_at":null,"received_at":"2026-10-17T23:00:05+00:00","estimated_bac_percent":null}
```

`estimated_bac_percent` is currently **always null**: render unavailable, not0.00. Raw ADC counts are not BAC; no client conversion or safe-to-drive verdict. Distinguish simulator/device. Acquisition `measured_at` may be null; `received_at` is server receipt time. No failed/no-trigger test is fabricated as zero; unsuccessful-attempt history isn't implemented. There is no `/v1/measurements/{id}` detail route; own session detail includes its result.

The pressure sensor is unavailable. Required duration metadata does not validate breath quality; no accepted DHT11/MQ threshold workaround proves a sober breath. Coordinate firmware-driven duration/quality changes with Nicholas before changing models/UX. iOS reads measurements, never submits device uploads or receives device credentials.

## 5. Generic game results + profile-wide points — live

`POST /v1/me/game-results`, same token; all five fields required:

```json
{"result_id":"2889d6a0-4719-4f23-a397-37c51d24129e","game_id":"trivia","score":8,"outcome":"win","data":{"correct_answers":8,"questions":10}}
```

Persist UUID **once** with the exact pending payload before sending; reuse after timeout/relaunch. First acceptance201, identical canonical retry200/original record, changed accepted fields409, another owner's UUID404. Never retry a conflict under a new UUID to manufacture points. Response adds `user_id`, `awarded_points:10`, `scoring_policy:"completion_v1"`, `source:"client_reported"` and server `created_at` to the five submitted fields.

- `game_id`: strict lowercase slug `^[a-z][a-z0-9_-]{0,63}$`; current UI examples Trivia/Pictionary. A stored slug is not an implemented engine.
- `score`: integer0–1000000, no boolean/string/float; game-specific raw score, **not** profile-wide award.
- `outcome`: `win|loss|draw|completed`.
- `data`: required object, `{}` allowed. Canonical UTF-8<=4096bytes; depth<=4 fromroot0, value nodes<=128 inclroot; keys1–64codepoints, arrays<=64items, strings<=512codepoints, finite numbers abs<=1e12. Whole POST<=32768bytes including streaming. See GAMES.md for exact validation/privacy.
- Server awards fixed10 participation points **once per unique saved completion**, independent of score/outcome/BAC. Client cannot submit owner/awardedpoints/total.
- These are authenticated **client-reported** outcomes, not verified gameplay/anti-cheat or currency/prizes. No manual “give points,” BAC/drinking/test rewards, public leaderboard or multiplayer/party backend.

`GET /v1/me/game-results?limit=50&offset=0&game_id=trivia` returns own paginated full result objects. Game filter optional; limit1–100/default50; offset>=0; newest created time/ID first. Auth errors are not an empty ledger.

`GET /v1/me/stats` supplies **separate** Me counters:

```json
{"user_id":"sms|opaque-example","total_points":10,"games_played":1,"wins":1,"per_game":[{"game_id":"trivia","total_points":10,"games_played":1,"wins":1,"best_score":8}]}
```

A real zero-result account has0totals/empty `per_game`. Error is unavailable, not zero. Wins count `win`; game count unique saved completions; totals derive from immutable ledger; per-game sortedID ascending, bestscore assumes higher isbetter. No `parties` count is returned: don't fabricate it. Profile GET/PUT remain unchanged. Private game/stats/profile responses/errors are no-store.

## 6. Existing device/session flow — unchanged

Public resolver `GET /d/kb-demo-01` returns `{"device_id":"kb-demo-01"}`. It's JSON, **not configured Universal Links**; doesn't arm/authenticate. Keep target through login, confirm then `POST /v1/devices/{device_id}/sessions` with `{}`. Don't forward tokens to arbitrary scanned origins.

User availability `GET /v1/devices/{device_id}`: state `AVAILABLE|ARMED|SAMPLING`; `online` separately uses30-second heartbeat freshness. Offline can be armed; don't equate arming with hardware readiness.

Arming201new/200sameownerretry, exclusive device,60-second server expiry; retry doesn't extend. Competing owner409device_busy. Poll own `GET /v1/sessions/{id}` aboutonce/second whileactive, stopon `COMPLETE|CANCELLED|EXPIRED`; otherstates `ARMED|SAMPLING`. Result is `measurement` whencomplete. Cancel `POST /v1/sessions/{id}/cancel` `{}`. Terminal session neverreusable; no silent rearm aftertimeout/conflict. Foreign/unknown IDs404. No WebSocket/SSE required; association doesn't prove who physically blew.

## 7. Errors and native acceptance

API error envelope: `{"error":{"code":"...","message":"..."}}`. Decode code, not exact message.401unauthorized/Bearerchallenge,404not_found,409device_busy/invalid_state/idempotency_conflict,410session_expired,413payload_too_large,422validation_error,503auth_unavailable,500internal_error. Handle transport/non-JSON errors too. Expired signing-key cache does not fall back to removed keys; temporary JWKS failure503 is not successful login or an absent account.

Liam owns actual Xcode/iPhone/authenticatedAPI acceptance. Verify real send/exchange→APIaccess token→profile save/photo/restore→same-subject history→game retry/stats/relaunch; account switching/privacy, invalid/expired/resendcodes, image/body errors, pending-result retries, deliberate device arming/expiry/polling. Keep existing UI/navigation and inspect localwork before editing. Report build/branch, sanitizedstage/code/time and pass/fail/notrun—no tokens/phones/images/OTPs.

Backend local/target fixtures, reviewed migration, protected public routes and healthy HTTPS are verified; **real native token/profile/history/game and real sensor acceptance are not**. Auth0 PostLogin feedback execution/new-recipient delivery remain separately unverified. Firmware/native NFCQR app launch/off-host recovery/OS reboot/calibration are not implemented by this release. GitHub CI is now published and merged in [PR #11](https://github.com/spherohero/kickbac/pull/11), with successful Python3.11/3.12 and Node22 checks on the [merged-main run](https://github.com/spherohero/kickbac/actions/runs/39085675988). This backend-only CI does not verify the iOS build. No additional accounts/paid services needed.
