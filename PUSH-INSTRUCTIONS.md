# PUSH-INSTRUCTIONS — QNX Lifeline Lab → public GitHub repo

**Status: READY TO PUSH — nothing has been pushed yet.** No remote is
configured, no commit exists, nothing left this machine. Run the steps
below (from the parent agent or Mad's browser/machine) to publish.

## 0. What is ready (verified 04 Dec 2026 ~11:20 WIB)

- `git init -b main` done in `~/workspace/emmi/entries/qnx/`; repo-local
  identity set to `Ahmad Mardadi <tuskdigital235@gmail.com>` (same as
  the Sela repo).
- `git add -A --dry-run`: **77 files, ~9.7 MB** — verified with
  `git check-ignore` that the exclusions hold:
  - EXCLUDED: `downloads/` (100 MB QSC installer), `build/` (compiled
    QNX binaries), `qemu-test/hello` + `qemu-test/image.ifs` (build
    outputs), `__pycache__/` + `*.pyc`, `install-baseline.log`,
    `video/frames/` (65 capture PNGs), `video/check-*.jpg`,
    `video/v2-*.jpg`, `video/concat.txt`.
  - INCLUDED: all source (`src/`, `host/`, `main.py`, `verify.sh`),
    docs (`README.md`, `TUTORIAL.md`, `VIDEO-NOTES.md`,
    `SELF-REVIEW.md`, `REPO-MAP.md`, `SETUP-LOG.md`, `AGENT-BRAIN.md`,
    `ATM_DOSSIER.md`, `ACCESS-SCOUT.md`, `REVIEW-POLA.md`,
    `PREFLIGHT.md`), evidence (`tests/` logs + screenshots + run
    table, `qemu-test/` boot logs), video (`demo-video.mp4`,
    `video/*.py`, `video/capture-log.json`, `video/cards/`,
    `video/voiceover-en.mp3` + script), `LICENSE` (Apache-2.0,
    identical to the Sela repo's license file).
- Secret scan passed: no password, activation key, or registration
  password anywhere in the folder (`grep` for the key/password strings
  returns nothing). The myQNX account email + license serial number do
  appear in `SETUP-LOG.md` — the entrant's own account identifiers,
  no credential value.
- `LICENSE` is Apache License 2.0, byte-identical to
  `tusk-digital-id/sela-private-notes` (Copyright 2026 Ahmad Mardadi).
  GitHub detects Apache-2.0 from this file and shows it in About —
  that is what the Devpost rules require.

## 1. Create the empty repo (GitHub web UI, account tusk-digital-id)

- Repo name: **`qnx-lifeline-lab`**
- Visibility: **Public**
- Create it **empty**: NO README, NO .gitignore, NO license from the
  web UI (all three already exist in the local folder).

## 2. Push (shell, in `~/workspace/emmi/entries/qnx/`)

```bash
cd ~/workspace/emmi/entries/qnx
git remote add origin https://github.com/tusk-digital-id/qnx-lifeline-lab.git
git add -A
git status    # expect 77 files, ~9.7 MB; must NOT list downloads/, build/, video/frames/
git commit -m "QNX Lifeline Lab: live microkernel-isolation lab for QNX 8.0 (Devpost QNX Global Hackathon)"
git push -u origin main
```

## 3. Verify on GitHub (do not skip)

- Repo is Public at `https://github.com/tusk-digital-id/qnx-lifeline-lab`
- About (right sidebar) shows **Apache License 2.0**
- `LICENSE` file present at repo root; `README.md` renders; `demo-video.mp4`
  is in the file list.

## 4. After the push (separate steps, NOT in this session)

1. Upload `demo-video.mp4` to YouTube as **PUBLIC** (Devpost requires
   public, < 3 min — the video is 2:15). Suggested title:
   "QNX Lifeline Lab — The server died. The app didn't. (QNX Global Hackathon)".
2. Run the preflight submit gate; submit to Devpost ONLY after it
   passes AND Mad says go. Deadline: 16 Dec 2026 02:00 WIB.
