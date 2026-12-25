# Server, database and app

**Proposed.** The live API is still schema 8 with 38 operations. The JSON below is real output from a prototype, using a simulated record.

## What the server keeps

The server stays the only owner of sessions, results and history. The unit and the phone hold a result only until the server confirms it.

| Data | Table | Change |
|---|---|---|
| Units | `devices` | None |
| Test sessions, one active per unit | `sessions` | None |
| Results | `measurements` | None. Signed results use the same rows and the same response |
| Parties, check-ins, games | existing tables | None |
| Unit public keys | `unit_keys` | New |
| The exact signed bytes behind each result | `signed_records` | New |

Never stored: Wi-Fi details, a private key, location, or any claim about who blew.

## Where it runs

The same place as today: one FastAPI container and one SQLite file on CircleNineteen. No new hosting is needed. Each unit runs one test at a time, so SQLite has plenty of room.

A verified snapshot is taken every day at 03:15 UTC. The server keeps seven, and Nicholas's PC keeps 30.

CircleNineteen is a temporary host. The unit knows no server address, so moving later means restoring a snapshot and changing DNS. No unit, sticker or app has to change.

## Migration 009

Additive. No existing table or row changes.

```sql
CREATE TABLE unit_keys (
 key_id TEXT PRIMARY KEY NOT NULL CHECK(length(key_id)=64),
 device_id TEXT NOT NULL REFERENCES devices(id),
 public_key BLOB NOT NULL UNIQUE CHECK(typeof(public_key)='blob' AND length(public_key)=65),
 created_at TEXT NOT NULL,
 revoked_at TEXT
);
CREATE UNIQUE INDEX one_current_unit_key ON unit_keys(device_id) WHERE revoked_at IS NULL;
CREATE TABLE signed_records (
 measurement_id TEXT PRIMARY KEY NOT NULL REFERENCES measurements(id),
 key_id TEXT NOT NULL REFERENCES unit_keys(key_id),
 test_counter INTEGER NOT NULL CHECK(typeof(test_counter)='integer' AND test_counter BETWEEN 1 AND 4294967295),
 record BLOB NOT NULL CHECK(typeof(record)='blob' AND length(record)=88),
 signature BLOB NOT NULL CHECK(typeof(signature)='blob' AND length(signature)=64),
 UNIQUE(key_id,test_counter)
);
PRAGMA user_version = 9;
```

`key_id` is the SHA-256 of the public key in hex.

## New routes

Three additions, 41 operations in total. All need the user's normal access token. No existing request or response changes.

### `GET /v1/devices/{device_id}/unit`

Tells the app this is a Bluetooth unit and which key to expect. Any other device returns 404.

```json
{
  "device_id": "kb-demo-01",
  "transport": "bluetooth",
  "protocol": 1,
  "service_uuid": "4b420001-6b69-636b-4241-432d74617001",
  "key_id": "b18b86ce1389e46de87aa4a5131ce83c1160fa33c087ab15b863574d31d8ff3c",
  "lease_seconds": 120
}
```

### `POST /v1/sessions/{session_id}/relayed-measurements`

The phone sends the unit's bytes in standard base64, unchanged.

```json
{
  "record": "S0JSMQEBAABvHCt6PU5PUIphm3wNHi8wC56NfGpfTj2cKxoPno18awAAAQAqAAAAnAEAAMYA1wK4C/gqYhMiDzYQpidQFKYAR7X5/wDQBwDwDQwAyCADAA==",
  "signature": "abB2tBKbChyY+z42qWgOrvlKdUgGG9c0B9FIyOhdUhkQe+Z03ctIDpxZB8ZneFqw7Cet5Jdb82ae2WRwmmVT4Q=="
}
```

`201` the first time, `200` with the same body for an exact repeat, even after the session has ended.

```json
{
  "session": {
    "id": "6f1c2b7a-3d4e-4f50-8a61-9b7c0d1e2f30",
    "device_id": "kb-demo-01",
    "user_id": "auth0|example",
    "status": "COMPLETE",
    "created_at": "2027-01-15T02:30:00+00:00",
    "expires_at": "2027-01-15T02:32:00+00:00",
    "completed_at": "2027-01-15T02:30:21+00:00",
    "measurement": {
      "id": "0b9e8d7c-6a5f-4e3d-9c2b-1a0f9e8d7c6b",
      "session_id": "6f1c2b7a-3d4e-4f50-8a61-9b7c0d1e2f30",
      "device_id": "kb-demo-01",
      "raw": { "sensor": "mq3", "value": 727, "unit": "adc_counts" },
      "breath_duration_ms": 4150,
      "source": "simulator",
      "measured_at": null,
      "received_at": "2027-01-15T02:30:21+00:00",
      "estimated_bac_percent": null
    }
  },
  "signal": {
    "measurement_id": "0b9e8d7c-6a5f-4e3d-9c2b-1a0f9e8d7c6b",
    "verification": "unit_signature",
    "response_ratio": 4.43,
    "elevated_baseline": false,
    "heater_out_of_range": false,
    "baseline_counts": 198,
    "peak_counts": 727,
    "peak_at_ms": 5200,
    "blow_ms": 4150,
    "heater_on_s": 412,
    "heater_mv": 4962,
    "battery_mv": 3874
  }
}
```

`session` is the existing session object. A real unit's result has `source: "device"`; this example carries the simulated flag, so it says `simulator`.

`response_ratio` is the sensor's resistance in clean air divided by its lowest resistance during the test. It is 1 when nothing changed and rises with alcohol. It is null if it cannot be worked out. Warm, damp breath can move it a little with no alcohol at all. **It is not a BAC.**

| Status | Code | Meaning | App should |
|---|---|---|---|
| 401 | `unauthorized` | Not signed in | Sign in, then send again |
| 404 | `not_found` | Not this user's session | Stop |
| 409 | `invalid_state` | Cancelled, already complete, or not a Bluetooth unit | Reload the session |
| 409 | `idempotency_conflict` | Same result ID or test number with different data | Stop |
| 410 | `session_expired` | Arrived after the 2 minutes | Stop. Start a new test |
| 422 | `signature_invalid` | **New code.** Changed, or from another unit | Stop |
| 422 | `validation_error` | Wrong size, format or session | Stop |

### `GET /v1/measurements/{measurement_id}/signal`

The same `signal` object, for history. 404 for other users' results and for results with no signed record.

## Server rules

1. Check the session belongs to this user, then look for an exact repeat, then the signature, then the session's state.
2. The session ID inside the signed record must match the address. That ties one record to one test.
3. Each unit's test number can be used once.
4. A Bluetooth unit's session lasts 120 seconds, because it covers the blow, the sensor's reading time and the upload. Others keep 60. The app already reads `expires_at`, so it needs no change for this.
5. Saving the result, its signed bytes and the finished session happens in one transaction.

## Setting up a unit

```bash
python -m kickbac.cli register-unit kb-demo-01 <public key hex>
python -m kickbac.cli revoke-unit kb-demo-01
```

Registering replaces any earlier key and permanently disables that unit's old bearer credential. It refuses the published test key, an invalid key, or a unit with a test in progress.

A second unit needs its own ID, key, sticker and QR code. Nothing else changes.

## Going live

Follow `deploy/circlenineteen/README.md`. This release changes the schema, so:

1. Take a snapshot and verify it.
2. Rehearse `init-db` on a copy of that snapshot. Compare every existing row before and after.
3. With Nicholas's approval, stop the API, migrate, start the new release, and check health and 41 operations.
4. Register the unit, then run one simulated signed test against a test account.

**Going back.** The old release refuses to start on schema 9. Rolling back means restoring the snapshot and losing anything saved since, so it needs Nicholas's explicit approval. Fixing forward is the normal choice.

## App changes for Liam

Existing builds keep working, but cannot use the unit until this is added.

1. Add `NSBluetoothAlwaysUsageDescription` to `Config/Info.plist`. Bluetooth works on the free Apple account.
2. After a tap, call the new unit route. On 404, keep today's behavior.
3. Scan for the service UUID and pick the unit whose **advertised** name equals the device ID. iOS can cache `peripheral.name`, so use the advertisement's local name.
4. Read INFO. The SHA-256 of the public key must equal `key_id`. If not, stop.
5. Show WARMING with its seconds left. Start only in READY.
6. Create the session with the existing arm or check-in route, then write START with the session ID's 16 bytes.
7. Draw progress from STATUS. Never infer a blow from a timer.
8. In RESULT, read the 152 bytes and **save them on the phone before uploading**. Send the first 88 as `record` and the last 64 as `signature`.
9. On a network error or a 5xx, send the same bytes again until 200 or 201. Stop on any other 4xx. Then write DONE.
10. If the unit reports an error or the player cancels, write CANCEL and call the existing cancel route.

Two current behaviors must change for a real unit:

- `startFromScan` requires `device.online`. A Bluetooth unit never sends a heartbeat, so use the unit's own READY state instead.
- The app link currently runs a six-second demo that saves 0.00. A tap on a real unit must never create a made-up reading. The demo can stay behind the on-screen hold.

The current models already accept the result: `breath_duration_ms` is now truly measured, the manual-timing fields are absent and `estimated_bac_percent` is null. History hides readings without a BAC, so agree with Nicholas how these appear.

## How the tap opens the app

| Route | Needs | Works on |
|---|---|---|
| Shortcuts automation, as today | A one-time setup on each phone | Free account |
| QR code on the case, scanned inside the app | Nothing | Free account |
| Tap opens the app directly | The paid program, the [Associated Domains](https://developer.apple.com/documentation/corenfc/adding-support-for-background-tag-reading) capability and one small file on our server | Every phone with the app |

Start with the first two. The sticker keeps its current link, `https://api.kickbac.vodka/d/kb-demo-01`, for all three. A tap or a page load alone never starts a test.
