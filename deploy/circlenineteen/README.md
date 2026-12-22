# CircleNineteen deployment (temporary host)

The API runs as one container behind the existing Traefik on `circlenineteen.me`
(ARM64, `129.80.54.150`). It replaces the destroyed Vultr VM. `deploy/ubuntu` is kept
for its backup script and as the record of the old host.

| Path on the server | Contents |
| --- | --- |
| `/opt/kickbac/compose.yaml`, `.env` | Compose project; `.env` sets `KICKBAC_RELEASE` and `KICKBAC_PUBLIC` |
| `/opt/kickbac/releases/<commit>/` | Source archive each image is built from |
| `/opt/kickbac/data/kickbac.sqlite3` | Database, owned by uid 10001 |
| `/opt/kickbac/backups/` | Daily verified snapshots at 03:15 UTC, seven kept |
| `/opt/kickbac/secrets/kb-demo-01.secret` | Device credential, root only. Never print or copy it |

Nicholas's homedante PC runs `pull_backup.py` daily (scheduled task
`kickBAC_Backup_Pull`), verifies the newest snapshot and keeps 30 in
`D:/nicho/kickbac/backups`. Snapshots contain private user data: keep them out of Git
and chat.

## Deploy a new commit

```bash
R=$(git rev-parse --short=7 HEAD)
ssh circlenineteen.me "mkdir /opt/kickbac/releases/$R"
git -c core.autocrlf=false archive HEAD backend deploy | ssh circlenineteen.me "tar -x -C /opt/kickbac/releases/$R"
ssh circlenineteen.me
sudo systemctl start kickbac-backup.service      # snapshot first
cd /opt/kickbac
sed -i "s/^KICKBAC_RELEASE=.*/KICKBAC_RELEASE=<commit>/" .env
docker compose build && docker compose up -d
```

Startup never migrates. If a release changes the schema, rehearse
`python -m kickbac.cli init-db` on a copy of a snapshot first, then stop the API and
run it with `docker compose run --rm`. To roll back code with an unchanged schema, set
the previous commit in `.env` and run `docker compose up -d`.

## Public address

Live since December 22, 2026. `api.kickbac.vodka` is a **DNS-only** A record to
`129.80.54.150` and `KICKBAC_PUBLIC=true`. If the host moves, change DNS before
enabling the route there, because failed certificate attempts are rate-limited. The firmware pins ISRG Root X1, so keep the Let's Encrypt resolver.
