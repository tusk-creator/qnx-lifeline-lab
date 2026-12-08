#!/usr/bin/env python3
"""QNX Lifeline Lab — main entry point (entry root).

Usage:
  python3 main.py build            # cross-compile both QNX binaries only
  python3 main.py test [--runs N]  # build + rebuild QEMU image + boot +
                                   # N fault-injection runs (default 5)
  python3 main.py dashboard [--port N] [--rebuild]
                                   # live dashboard against real QEMU:
                                   # boot, show server/client live, KILL
                                   # SERVER button, reconnect ms on screen
  python3 main.py evidence [--runs N] [--from-log LOG]
                                   # fault-injection session + Safety-Case
                                   # Evidence File pack (evidence/<session>/):
                                   # per-kill JSON artefacts, evidence.json,
                                   # one-page EVIDENCE.md. --from-log
                                   # regenerates the pack from an existing
                                   # raw log without booting QEMU.

The real work lives in host/lifeline_lab.py (core) and host/dashboard.py
(live dashboard). See REPO-MAP.md for the one-page map of this entry,
and verify.sh for the pass criteria (written before the first run; do
not change after a failed run).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "host"))

import lifeline_lab  # noqa: E402

if __name__ == "__main__":
    sys.exit(lifeline_lab.main())
