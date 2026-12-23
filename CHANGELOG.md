# Changelog

## 1.6.1 — 2026-12-23

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Bugfix: three models added to `server/pipeline/pricing.json`**, all verified against the official
pricing page on 2026-12-23 (per MTok: input / output / cache read / cache write):

- `claude-opus-5-6` — $4 / $20 / $0.20 / $5, the same as Opus 5.5.
- `claude-sonnet-5-6` — $2 / $10 / $0.10 / $2.50, the same as Sonnet 5.5.
- `claude-fable-5-2` — $8 / $40 / $0.20 / $10. This entry was missing since the model's release,
  so Fable 5.2 usage was costed at the Opus 4.7 fallback rates: input, output and cache writes
  37.5% too low, cache reads 2.5× too high. In a cache-heavy mix the two errors can nearly cancel
  in the total, but the per-category split was wrong.

Cost is recomputed from the ledger on every run, so the corrected rates apply to all past usage of
these models once deployed.

**Unknown models now fall back to the previous model of the same family.** A model missing from
the table used to be costed at Opus 4.7 rates whatever it was. It is now costed at the newest
priced model of its own family that is not newer than it (`claude-opus-5-7` → `claude-opus-5-6`,
`claude-haiku-5-6` → `claude-haiku-5-5`); a model older than everything priced in its family gets
the oldest one there. Opus 4.7 remains the fallback for an unknown family or an ID that does not
parse. This is still a guess — new releases have changed price before — so the
`WARN: model 'X' not in pricing table; using Y rates` log line stays, now naming the model whose
rates were used, and the table still needs the real entry.

Apply with the normal `git pull && ./server/deploy.sh`, then
`./server/pipeline/provision-remote.sh --update all` so fragments get the updated table and
`extract.py`.

## 1.6.0 — 2026-12-19

**Plans without a session limit.** Some plans have no 5-hour session limit; the usage endpoint
then reports no session bucket at all while the weekly one is still there (the feed carries
`session: null`). A session bar could never fill on such a plan, so the badge now falls back to
weekly, decided from the live feed each time it draws:

- **Home screen:** an avatar line set to MY SESSION draws your weekly bar instead, and a RIVAL
  SESSION line draws the rival's weekly so the two stay comparable. If only the rival has no
  session limit, only the rival's line falls back.
- **OPTIONS > DISPLAY** shows what the line really draws, e.g. `MY WEEKLY (AUTO)`. The saved
  setting is not changed, so the session bar returns by itself if a session reading shows up.
- **Avatar stress** follows weekly (from 80%) when there is no session limit.
- USAGE LIMITS is unchanged: SESSION and SESSION RESET read `-`.

**Fable weekly limit on USAGE LIMITS.** The usage endpoint reports the Fable weekly limit as its
own counter; `usage-monitor.py` now publishes it as `weekly_fable` in `claude-limits.json`, and it
is folded into the competitor feed with the other limits. USAGE LIMITS shows it as a third FABLE
bar for you and for your opponent (row spacing tightens to fit). It resets with WEEKLY, so it has
no countdown of its own. New option **OPTIONS > DISPLAY > SHOW FABLE USAGE**, on by default. The
rows appear only once your own feed carries the field; an opponent whose server is not updated
yet shows `-`.

**MODELS > BY TURNS** drops the decimal from 10K up (`37K`, not `37.1K`), so the count no longer
runs into a full-width bar.

`/viewscreens` mirrors all three changes.

Firmware: reinstall the app (`tools/install-app.py`). Server: `git pull && sudo ./server/deploy.sh`;
`usage-monitor.py` and `extract.py` changed, so fragments also need
`sudo ./server/pipeline/provision-remote.sh --update all` from main — until then a fragment's
reading carries no `weekly_fable` and the FABLE rows come and go with whichever box polled last.

## 1.5.10 — 2026-11-14

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Typed word/char stats now use Claude Code's paste markers.** Since Claude Code 2.1.280 the
VS Code chat box marks a paste of more than 800 characters or more than 2 line breaks in the
transcript (`<pasted_content id="…">` … `</pasted_content id="…">`). For prompts written by the
VS Code extension at 2.1.280 or later, `extract.py` now cuts those blocks out and counts only the
text typed around them:

- A long hand-typed prompt counts in full — the 600-word drop from 1.4.1 no longer applies to
  these prompts.
- Text typed before or after a paste is kept. Previously a prompt that opened with a marked paste
  was skipped whole, and one with typed text first was either counted paste and all or dropped by
  the 600-word rule.
- A prompt that is nothing but a paste is not counted as a prompt, as before.

Unchanged: the markdown-document drop and the code-fence strip still apply everywhere, and
prompts from clients that don't mark pastes (anything before 2.1.280, and the terminal CLI, whose
transcript format is unverified) keep the 600-word rule — so history recorded before the markers
existed is counted exactly as before. Pastes under the marking threshold carry no marker and
still count as typed (bounded noise).

The live monitor also recognises a prompt that opens with a marked paste as a human prompt.

**Subagent undercount fixed upstream.** Claude Code 2.1.307 fixes
[anthropics/claude-code#84223](https://github.com/anthropics/claude-code/issues/84223) (subagent
transcripts losing their final usage record); a check on 2.1.325 found no lost records. Nothing
changes in how ccstats counts: `lost_usage_requests` stays, because sessions recorded before
2.1.307 remain undercounted and the counter shows how many requests that affects. The README,
schema notes and the extract `WARN` now say the caveat applies to sessions recorded before
2.1.307 only.

Changelog tidy-up: the deploy instructions in four older entries (1.5.2, 1.5.6, 1.5.7, 1.5.9)
no longer name a box-specific account.

Retroactive for retained transcripts, as usual: metrics are recomputed per session on every
extract run. Apply with the normal `git pull && sudo ./server/deploy.sh`; `extract.py` and
`live-monitor.py` changed, so fragments also need
`sudo ./server/pipeline/provision-remote.sh --update all` from main.

## 1.5.9 — 2026-10-07

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Bugfix: `claude-haiku-5-5` added to `server/pipeline/pricing.json`** ($0.10/$0.50 per MTok,
cache read $0.01, cache write $0.125 — the rates for prompts up to 100k tokens, verified against
the official pricing page on release day). Without the entry, Haiku 5.5 usage was costed at the
Opus 4.7 fallback rates — roughly 50× too high.

Known simplification: Haiku 5.5 is the first model priced by prompt length — a request whose prompt
exceeds 100k tokens pays 5× ($0.50/$2.50, cache read $0.05, cache write $0.625). The pipeline
banks per-model token totals, not per-request prompt sizes, so every Haiku 5.5 request is priced
at the ≤100k rate; long-prompt requests are under-costed. A known follow-up.

**Pricing change: `claude-sonnet-5-5` cache read lowered to $0.10** (from $0.20, i.e. 0.05×
input), effective 2026-10-07 per Anthropic's announcement and the pricing page's prompt-caching
section (the page's main model table still showed $0.20 on the day). The table holds one rate per
model and cost is recomputed from the ledger each run, so the new rate applies to Sonnet 5.5's
whole history: cache reads from 2026-09-28 to 2026-10-06 are now under-costed by half. That gap is
fixed in size and shrinks as a share of the total over time — accepted as the simpler choice over
date-windowed rates.

Apply with the normal `git pull && ./server/deploy.sh`, then
`./server/pipeline/provision-remote.sh --update all` so fragments get the updated table.

## 1.5.8 — 2026-10-05

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Bugfix: a transcript line that is valid JSON but not an object no longer aborts the run.**
`parse_session_records` in `server/pipeline/extract.py` only caught `JSONDecodeError`, so a line
holding a bare integer (seen in the wild: a `0` left mid-file by a torn write when a box crashed)
raised `AttributeError: 'int' object has no attribute 'get'` and killed the whole extract. On a
fragment node that meant `ccstats-fragment.service` failed every minute and nothing was uploaded,
so the box's stats on the main server silently froze at the last good shipment — while the live
shipper kept working, so nothing looked down. The parser now skips such lines and logs one
`WARN: skipping non-object transcript line <file>:<line> (<type>)`.

The same guard was added to the other transcript readers (`live-monitor.py`,
`bottleneck-monitor.py`) and to the `~/.claude/.credentials.json` reader in `usage-monitor.py`,
which made the same object assumption. Apply with the normal `git pull && ./server/deploy.sh`,
then `./server/pipeline/provision-remote.sh --update all` so fragment nodes get the fixed
`extract.py`; a stuck node ships again on its next timer tick.

## 1.5.7 — 2026-09-28

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Bugfix: `claude-sonnet-5-5` added to `server/pipeline/pricing.json`** ($2/$10 per MTok, cache
read $0.20, cache write $2.50 — the same rates as Sonnet 5, verified against the official pricing
page on release day). Without the entry, Sonnet 5.5 usage logged `WARN: model 'claude-sonnet-5-5'
not in pricing table` and was costed at the Opus 4.7 fallback rates ($5/$25, cache read $0.50,
cache write $6.25) — 2.5× too high on every token type.

Cost is recomputed from the ledger's per-model token counts each run, so deploying this
retroactively corrects any historical Sonnet 5.5 cost. Apply with the normal
`git pull && ./server/deploy.sh`, then `./server/pipeline/provision-remote.sh
--update all` so fragments get the updated table.

## 1.5.6 — 2026-09-22

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Bugfix: `claude-opus-5-5` added to `server/pipeline/pricing.json`** ($4/$20 per MTok, cache
read **$0.20**, cache write $5.00 — verified against the official pricing page on release day).
Without the entry, Opus 5.5 usage logged `WARN: model 'claude-opus-5-5' not in pricing table` and
was costed at the Opus 4.7 fallback rates ($5/$25, cache read $0.50, cache write $6.25) — input,
output and cache-write cost overstated by 25%, cache-read cost by 150%. Note the cache-read rate:
Opus 5.5 prices cache hits at 0.05× input, not the usual 0.1× (like Fable 5.1's 0.025×, it breaks
the common ratio).

Cost is recomputed from the ledger's per-model token counts each run, so deploying this
retroactively corrects all historical Opus 5.5 cost. Apply with the normal
`git pull && ./server/deploy.sh`, then `./server/pipeline/provision-remote.sh
--update all` so fragments get the updated table.

Still open (tracked in `TODO.md`): 1-hour cache writes ($8.00 on Opus 5.5) are priced at the
5-minute rate.

## 1.5.5 — 2026-09-08

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Bugfix: `deploy.sh` now keeps systemd units (and the logrotate policy) in step with the repo.**
1.5.4's `--history-db` never took effect on a box updated with a non-root deploy: unit files were
only rendered inside the one-time de-root step, so the code was current while
`ccstats-usage.service` kept its old `ExecStart` — the `limit_readings` table was never created.
The same gap silently kept the old 8-generation logrotate policy. Now:

- Every deploy on a migrated box renders each installed unit's template and compares it with
  `/etc/systemd/system/<unit>` (the live monitor's per-box `ExecStart` is preserved, as before).
  A **root** run re-installs the ones that differ, runs `daemon-reload`, and restarts the two
  daemons if their units changed. A **non-root** run cannot write `/etc`, so it ends with a loud
  banner listing the stale units / logrotate policy and asks for one `sudo ./server/deploy.sh`.
  Up-to-date boxes print `units: up to date with templates`.
- **To pick up 1.5.4 on an existing box:** `git pull && sudo ./server/deploy.sh` once. The table
  appears at the next 2-minute tick.
- README: the `limit_readings` example now uses python's `sqlite3` module (the CLI isn't
  necessarily installed) and runs as `ccollector`.

## 1.5.4 — 2026-09-08

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Limits readings get a real home, and logs keep a year.**

- **`limit_readings` table in the ledger.** `usage-monitor.py --history-db <ledger.db>` appends
  every *served* reading (after the cross-server merge, so it's the authoritative account-wide
  number) to a small table in `ledger.db`: UTC `ts`, `server`/`source`, `stale`, session/weekly/
  opus/sonnet utilization + `resets_at`, extra-usage credits, limit-hit counts. Consecutive
  identical stale readings collapse to one row (an idle night is one row, not 300). Analyses like
  "how often do I hit the session cap" are now a SQL query instead of a log parse, and the readings
  ride along in the ledger's snapshot backups. The write is best-effort: a DB error is logged and
  never blocks the feed. `ccstats-usage.service` on MAIN passes the flag; remotes don't (main
  records the merged reading). `deploy.sh` re-renders the unit — nothing to migrate; the table is
  created on first run.
- **`ledger.db.bak` is now taken with the SQLite online backup API** instead of a raw file copy,
  since the ledger now has a second (2-min) writer.
- **logrotate keeps 52 weekly generations** (was 8 ≈ two months) for `/var/log/ccstats/*.log` and
  the legacy `/var/log/claude-stats*.log`. `usage.log`, the chattiest, is well under 1 MB/week
  compressed, so a year costs nothing. `deploy.sh` reinstalls the policy; older compressed
  generations already deleted are gone, the new limit applies from the next rotation.

## 1.5.3 — 2026-09-08

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Per-remote SSH port for `provision-remote.sh`.** Two machines behind one NAT can't both be reached
on port 22, and the registry had no way to say otherwise. Now:

- Adding a remote asks for its SSH port (default 22) right after `user@host`, and records it as a
  `port=` line in `/opt/claude-stats/remotes.d/<label>.conf`.
- `--update` and `--enable-live` read `port=` from the entry and pass it to every ssh/scp call
  (`-p` / `-P`). Existing entries have no `port=` line and keep using 22 — nothing to migrate. To
  move an already-provisioned remote to another port, add `port=20022` to its `.conf` by hand.
- `--list` shows `host:port` when the port isn't 22.
- The host-key-mismatch diagnosis prints the matching `ssh-keygen -R '[host]:port'` for non-22
  entries (known_hosts keys those differently), and the "remote log" hints include `-p`.

The upload direction (remote → main over sftp) is unchanged and still expects main on port 22.

## 1.5.2 — 2026-09-08

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**Bugfix: `claude-fable-5-1` added to `server/pipeline/pricing.json`** ($10/$50 per MTok, cache
read **$0.25**, cache write $12.50 — verified against the official pricing page). Fable 5.1 was
missing, so every extract/competitor run logged `WARN: model 'claude-fable-5-1' not in pricing
table` and costed its usage at the Opus 4.7 fallback rates ($5/$25, cache read $0.50, cache write
$6.25) — input, output and cache-write cost halved, cache-read cost doubled. Note the cache-read
rate: Fable 5.1 prices cache hits at 0.025× input (a quarter of Fable 5's $1.00), not the usual
0.1× — the pricing playbook in `CLAUDE.md` no longer assumes the 0.1× ratio.

**Bugfix: `claude-sonnet-5` corrected to $2/$10 per MTok** (cache read $0.20, cache write $2.50).
The table carried the $3/$15 "standard" rate on the assumption the launch pricing would end on
2026-08-31; Anthropic has since made $2/$10 the standard price and cancelled the increase, so the
old entry overestimated Sonnet 5 cost by 50% across its whole history.

Cost is recomputed from the ledger's per-model token counts each run, so deploying this
retroactively corrects all historical Fable 5.1 and Sonnet 5 cost. Apply with the normal
`git pull && ./server/deploy.sh`; fragments get the updated table via
`./server/pipeline/provision-remote.sh --update all` from main (provision-remote ships
`pricing.json` alongside `extract.py`).

Known remaining gap (not fixed here, tracked in `TODO.md`): every cache write is priced at the
5-minute rate (1.25× input), but Claude Code's usage records split `cache_creation` into
`ephemeral_5m_input_tokens` / `ephemeral_1h_input_tokens`, and the 1-hour writes cost 2× input.
Local transcripts on the dev seat show ~89% of Fable 5 cache-write tokens are 1-hour writes, so
cache-write cost is under-counted by roughly a third on that model. Fixing it needs a new ledger
column, so it is a separate change.

## 1.5.1 — 2026-09-07

Server/pipeline-only patch — no firmware change (the version number moves in lockstep).

**`provision-remote.sh` explains a changed remote host key** instead of failing with the generic
"can't connect — was the bootstrap line pasted (BOOTSTRAP_OK)?". The connect probe discarded
ssh's stderr, so a remote whose host key no longer matched `/root/.ssh/known_hosts` (reinstalled
VM, hostname pointing at a different machine) was indistinguishable from a missing bootstrap
line. The probe now lives in one `ssh_check` helper used by the add-remote, `--update` and
`--enable-live` paths, and reports:

- **host-key mismatch** — the fingerprint the remote presented, a reminder that an unexpected
  change can mean a man-in-the-middle, how to compare it on the remote, and the exact
  `ssh-keygen -R <host>` to run before retrying;
- **key refused** (`Permission denied`) — the original bootstrap hint, now only for the case it
  was written for;
- **anything else** (timeout, DNS, refused) — ssh's own message, then "can't connect".

`--update all` keeps its per-remote behaviour: a remote that fails the probe is reported and
skipped, the others still update.

## 1.5.0 — 2026-09-02

Badgeware **firmware 3** compatibility for the Tufty badge, plus two independent rendering/power
fixes found while validating the update. Firmware-only release — no server or pipeline changes, so
stats boxes need nothing beyond the usual `git pull` (the deploy only refreshes `/viewscreens`).

**Firmware 3 (v3.0.2 / MicroPython 1.28) support.** The firmware itself was already
API-compatible (fonts, TLS, WiFi, graphics, State all verified); the two real changes:

- `main.apply_brightness` no longer remaps the UI brightness onto a 0.45–1.0 usable band. v3's
  display driver floors any non-zero backlight at its dimmest visible level itself, so the old
  remap would double-apply and brighten the dim-on-battery mode; the UI value now passes straight
  through, with a 5% floor (on v3, brightness 0.0 turns the panel fully off).
- `tools/enable-autoboot.py` rewritten for the v3 launcher menu: app paths are absolute now, and
  the tile-colour override targets the menu's single `COLORS` list (v2's `bold`/`faded` pair is
  gone). The tool refuses loudly if the menu's colour model changes again. Re-run it after
  flashing v3 — a firmware update always restores the stock menu.

Updating the badge: back up your own files first (the update wipes the FAT filesystem —
`/system/wifi.txt` in particular; `/secrets.py` and `/state/` live on the LittleFS volume, which
survived the update in our testing, but back them up over `mpremote` anyway), flash the v3
`with-filesystem` UF2, then reinstall with `tools/install-app.py` and re-run
`tools/enable-autoboot.py`.

**Centred-text glyph fusing fixed** (pre-existing, all firmware versions): centring a string of
odd pixel width landed every glyph on a half-pixel phase, where rounding alternates direction per
column — after a narrow odd-advance glyph (the digit `1`) the next glyph rounded one pixel closer
and the pair fused (e.g. "11H" drew the `1` touching the `H`). The string origin is now quantized
to an integer before glyphs are placed; verified by on-device pixel scan.

**Charging sweep now requires demonstrated charge progress.** The charger asserts its "charging"
line even when delivering no current (and never signals "done"), so the footer sweep could animate
indefinitely. The gauge now tracks the smoothed voltage: the sweep shows only after a real rise
(≥10 mV) and stops after a 10-minute plateau — a genuine charge proves itself within a minute or
two, a stalled or faulty charger just shows the normal level bars. Note for v3: the badge reads
`battery_voltage()` ~88 mV higher than v2 on the same cell, so the voltage-gated "full" icon
triggers slightly earlier than before (~93% true charge).

## 1.4.1 — 2026-09-01

Data-quality fix: long pasted content no longer inflates the typed word/char stats. Claude Code
stores pasted text inlined in the transcript with no marker, so pasted documents, logs, and model
output counted as words the user "typed" — a single paste could add thousands of bogus words, and
prose-like pastes evade both existing defenses (the code-fence strip and the markdown-document
drop). `extract.py` now drops any user prompt longer than **600 words** (`PASTE_DROP_WORDS`,
counted after URL stripping) whole — from `user_words`, `user_chars`, `user_chars_typed` and the
prompt count, same treatment as the markdown-document rule.

The 600 cutoff was calibrated against ~4,000 counted prompts from two users over 3-4.3 months of
transcripts: genuine hand-typed prompts virtually never exceed it (worst case 3 of 2,088, 0.14%),
while the large pastes this targets sit far above it. Known, accepted trade-offs: a typed preamble
above a long paste is dropped with it, and pastes under 600 words still count (bounded noise —
each adds at most 600 words, versus the unbounded inflation removed).

**Retroactive for retained transcripts:** word/char metrics are recomputed per session on every
extract run and the ledger row is replaced wholesale, so history self-corrects as far back as
transcripts still exist on disk, on the first run after updating. Sessions whose transcripts were
already pruned keep their old counts.

Apply with the normal `git pull && sudo ./server/deploy.sh`; `extract.py` changed, so fragments
also need `sudo ./server/pipeline/provision-remote.sh --update all` from main. **Note:** on clones
made before 2026-08-17, `git pull` will stop with a one-time "divergent branches" error (the
history was rewritten that day to scrub a private email address from commit metadata) — the fix is
in `server/README.md` → "Updating".

## 1.4.0 — 2026-08-05

Surface an upstream Claude Code bug that makes subagent output-token totals a **lower bound**:
the CLI's transcript writer omits the final cumulative usage record on ~20% of subagent API
requests (reproduced on 2.1.177 and 2.1.222; main-session files are unaffected — they always
backfill). The missing record is the only place a request's true output tokens — including ALL
extended-thinking tokens — ever appear, so the loss is invisible and unrecoverable from the
transcript: reasoning-heavy agent workloads can be undercounted several-fold. **This is a bug
Anthropic has to fix**; reported upstream with a minimal repro as
[anthropics/claude-code#84223](https://github.com/anthropics/claude-code/issues/84223). Once
fixed, new sessions heal automatically (historical losses can't be recomputed — pruned
transcripts are gone).

What ccstats now does about it (detection, not correction — the missing tokens never reached
disk):

- **New `lost_usage_requests` metric** (per session in the ledger; surfaced in `totals` and per
  project in `projects[]`): the exact count of affected requests, detected by the absence of any
  `stop_reason`-bearing usage record for a requestId (validated against harness-side metering —
  zero false positives; where the final record exists, ccstats' keep-max parse is exact).
  Additive schema field — no `schema_version` bump; older rows read as 0.
- Extract runs log a single `WARN` with the affected-request count when > 0.
- Defensive hardening: workflow `journal.jsonl` files are skipped by name (they carry no usage
  today; future-proofs the sums), and server-side web counters (`usage.server_tool_use`) are
  banked per-requestId (`server_web_search`/`server_web_fetch`, zero observed today).
- Docs: README "known accuracy caveat" + `docs/schema.md` field notes.

Apply with the normal `git pull && sudo ./server/deploy.sh`; `extract.py` changed, so fragments
also need `sudo ./server/pipeline/provision-remote.sh --update all` from main.

## 1.3.4 — 2026-08-01

Bugfix: subagent launches spawned via the Workflow tool were never counted — a project doing all
its agent fan-out through workflows showed 0 agents despite hundreds of real subagent runs.
Workflow launches write no `Agent`/`Task` tool_use block in the parent transcript; the only
on-disk evidence of each launch is its sidechain file under
`<sessionId>/subagents/workflows/wf_*/agent-*.jsonl`. `extract.py` now counts those files as
launches (dated by each file's first timestamp) and also accepts the older CLI's `Task` tool name
alongside `Agent`. Launches are banked per session as a new `agent_launches` metric; aggregation
falls back to a legacy row's `Agent`+`Task` tool counts, so pre-existing ledger rows keep their
historical numbers. Counts recompute from transcripts each run, so deploying backfills agent
history for any transcript still on disk. Apply with the normal `git pull && sudo
./server/deploy.sh`; `extract.py` changed, so fragments also need
`sudo ./server/pipeline/provision-remote.sh --update all` from main.

## 1.3.3 — 2026-07-25

Bugfix: added `claude-opus-5` to `server/pipeline/pricing.json` ($5/$25 per MTok, cache read
$0.50, cache write $6.25 — same rates as Opus 4.8; verified against the official models
overview). Same shape as the 1.3.2 Sonnet 5 fix: without the entry, every extract/competitor
run logs `WARN: model 'claude-opus-5' not in pricing table` and costs its usage at the
fallback model's rates. Cost is recomputed from the ledger's per-model token counts each run,
so deploying this retroactively corrects all historical Opus 5 cost. Apply with the normal
`git pull && sudo ./server/deploy.sh`; fragments get the updated table via
`sudo ./server/pipeline/provision-remote.sh --update all` from main (provision-remote ships
`pricing.json` alongside `extract.py`).

## 1.3.2 — 2026-07-16

Bugfix: added `claude-sonnet-5` to `server/pipeline/pricing.json` ($3/$15 per MTok, cache read
$0.30, cache write $3.75). It was missing, so every extract/competitor run logged
`WARN: model 'claude-sonnet-5' not in pricing table` and costed its usage at Opus 4.7 rates
(overestimate). Cost is recomputed from the ledger's per-model token counts each run, so
deploying this retroactively corrects all historical Sonnet 5 cost. Apply with the normal
`git pull && sudo ./server/deploy.sh`.

## 1.3.1 — 2026-07-03

Bugfix: on the main server, `deploy.sh`'s de-root migration now pre-creates the
`/var/log/ccstats/*.log` unit logs owned by `ccollector` (and re-owns root-created ones on
already-migrated boxes). systemd's `StandardOutput=append:` creates missing files as root, which
the `su ccollector` logrotate rule could neither truncate nor recreate — so rotation silently
skipped them. Peers already got this in v1.3.0 via `migrate-peer.sh`. Apply with the normal
`git pull && sudo ./server/deploy.sh`.

## 1.3.0 — 2026-07-03

**Fragment nodes (peers) no longer run as root** — the peer half of the v1.2.1 de-root:

- The every-minute root cron (`/etc/cron.d/ccstats-fragment`) becomes `ccstats-fragment.timer`
  + `.service`, running `ship-fragment.sh` as the unprivileged `ccollector` user with
  `CAP_DAC_READ_SEARCH` only, sandboxed exactly like main's oneshots (`ProtectSystem=strict`,
  `ProtectHome=tmpfs` + scope-refresher drop-ins, `NoNewPrivileges`, `PrivateTmp` — safe: the
  fragment/limits tmp files and the sftp upload share the unit). Log:
  `/var/log/ccstats/fragment.log` (logrotate updated; the legacy log rotates until it ages out).
- The sftp **data key moves out of `/root/.ssh`** to `/var/lib/ccstats/.ssh/ccstats_frag`
  (ccollector, 0600, seeded `known_hosts`). `ship-fragment.sh` takes the key path as an optional
  3rd arg / `CCSTATS_FRAG_KEY` env with per-uid defaults, so it stays fully root-compatible on
  un-migrated peers.
- A peer live monitor is re-rendered onto the shared de-rooted template (`ccollector` +
  `CAP_SYS_PTRACE`, per-box `ExecStart` ship args preserved, `RuntimeDirectory=ccstats` for the
  shipper's ssh ControlPath). The scope refresher now runs on peers too — new users are picked
  up automatically, zero manual steps.
- **Migration is automatic from the MAIN server**: every `provision-remote.sh` path (fresh
  provision, `--update`, `--enable-live`) ships a kit and runs the new `migrate-peer.sh` on the
  peer — idempotent and fail-safe: the root cron is retired only after one shipment is verified
  through the new unit (explicit `OK ... shipped` markers in the ship log), everything displaced
  is quarantined in a dated dir (one `mv` from rollback), and any failure restores root mode
  with a clear notice. systemd < 240 peers decline and stay root-mode (same threshold as main).
  A hand-added `ship-limits.sh` cron (the pre-1.3.0 cross-server limits stopgap) is quarantined
  too — `ship-fragment.sh` has shipped the limits reading every minute since the gap was closed.
- Data formats and the upload contract are unchanged: a v1.2.1 main accepts a v1.3.0 peer and
  vice versa. `deploy.sh` still deliberately skips peer boxes (they migrate via
  `provision-remote.sh`, never via `deploy.sh`).

## 1.2.1 — 2026-07-02

Firmware and server now share **one project version** (this file + `firmware/version.py`
+ the git tag move together; no separate firmware numbering).

**The pipeline no longer runs as root.** Everything now runs as a dedicated unprivileged
system user, `ccollector`, in sandboxed systemd units:

- Root crons → systemd timers: `ccstats-extract.timer` (5 min), `ccstats-usage.timer`
  (2 min), `ccstats-competitor.timer` (2 min, odd minutes), plus an on-demand
  `ccstats-backup.service`. The two daemons (`claude-live-monitor`,
  `claude-bottleneck-monitor`) keep their names but drop root.
- Privileges are exactly two capabilities: `CAP_DAC_READ_SEARCH` (read-only access to the
  0600 `~/.claude` files — the product's function) and, for the live monitor only,
  `CAP_SYS_PTRACE` (`/proc/<pid>/io` for the working/idle signal). Units are sandboxed
  (`ProtectSystem=strict`, `ProtectHome=tmpfs` + explicit bind-mounts, `NoNewPrivileges`,
  `PrivateTmp`, …) so only `~/.claude` dirs and `~/projectname.txt` are visible, and writes
  are confined to `/opt/claude-stats`, `/var/www/stats`, `/var/log/ccstats`.
- **New users are still picked up automatically**: a root-owned scope refresher
  (`ccstats-refresh-scope`, path watch on `/home` + 10-min sweep) rebinds new users'
  `~/.claude` into the sandbox — zero manual steps, same as before.
- **Updating is unchanged:** `git pull && sudo ./server/deploy.sh` migrates existing
  installs automatically, idempotently, and fail-safe — if any step fails, the previous
  root crons/units are restored and the box keeps running exactly as before, with a
  pointer to the assisted path (`docs/migrate-derootify.md`, a Claude Code playbook).
  `--no-migrate` skips the step on purpose.
- Ownership split: state (ledger, dbs) → `ccollector`; code + secrets (config, tokens,
  remote keys) → the operator (repo-checkout owner), who joins the `ccollector` group for
  read access to state. On boxes with a non-root operator, later code deploys work
  **without sudo**: `./server/deploy.sh` (service restarts via narrow scoped-sudo rules,
  if granted).
- Logs move to `/var/log/ccstats/*.log` (logrotate policy updated; legacy
  `/var/log/claude-stats*.log` still rotated until it ages out).
- `provision-remote.sh` no longer regenerates the main live-monitor unit (which would
  have re-rooted it) — it only swaps the `ExecStart=` line when enabling merge; and it
  keeps the webroot ccollector-owned on de-rooted boxes (it used to re-own it to root,
  which broke the collectors' feed writes).
- Fragment nodes (peers) are unchanged this release — still root cron + sftp; their
  de-root ships in a later release via `provision-remote.sh`. All scripts remain fully
  root-compatible for legacy/peer boxes.

## 1.1.1 and earlier

Predate this file — see the git history. 1.1.1 (battery charging-sweep fix) was the
last root-mode release.
