#!/usr/bin/env python3
"""Deterministic unit checks for host/evidence.py pure functions.

No QEMU, no network, no model. Run: python3 tests/evidence_unit_test.py
Exit 0 = all checks pass. This is the code-review substitute while the
Gemini free quota is exhausted (429, reset ~15:00 WIB 8 Des 2026):
the parser itself is already validated empirically — replay of the
4 Dec and 7 Dec raw logs reproduces tests/run-table.md exactly, and
regeneration is byte-identical.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "host"))
import evidence as ev


def check(name, got, want):
    ok = got == want
    print("%s %s: got %r, want %r" % ("OK " if ok else "FAIL", name, got, want))
    return ok


all_ok = True

# percentile: nearest-rank. N=5 -> p99 == max; p50 == median.
all_ok &= check("p50 of [102,102,103,103,103]",
                ev.percentile([102, 102, 103, 103, 103], 50), 103)
all_ok &= check("p99 of [102,102,103,103,103]",
                ev.percentile([102, 102, 103, 103, 103], 99), 103)
all_ok &= check("p99 of [317,215,318,211,210]",
                ev.percentile(sorted([317, 215, 318, 211, 210]), 99), 318)
all_ok &= check("p50 of [317,215,318,211,210]",
                ev.percentile(sorted([317, 215, 318, 211, 210]), 50), 215)
all_ok &= check("p50 of single [100]", ev.percentile([100], 50), 100)
all_ok &= check("p99 of single [100]", ev.percentile([100], 99), 100)
all_ok &= check("p50 of empty", ev.percentile([], 50), None)

# stats_for: skips None and negatives; mean rounded to 1 decimal.
s = ev.stats_for([502, 501, 501, 501, 502])
all_ok &= check("stats n", s["n"], 5)
all_ok &= check("stats min", s["min"], 501)
all_ok &= check("stats p50", s["p50"], 501)
all_ok &= check("stats p99", s["p99"], 502)
all_ok &= check("stats max", s["max"], 502)
all_ok &= check("stats mean", s["mean"], 501.4)
s = ev.stats_for([None, -1])
all_ok &= check("stats all-invalid n", s["n"], 0)
all_ok &= check("stats all-invalid max", s["max"], None)
s = ev.stats_for([103, None, 204])
all_ok &= check("stats mixed n", s["n"], 2)
all_ok &= check("stats mixed max", s["max"], 204)

# verdict_for: fixed criteria; missing/negative data = FAIL.
good = {"detection_ms": 502, "reconnect_ms": 103, "lost": 0, "beats_after": 5}
all_ok &= check("verdict good", ev.verdict_for(good), "PASS")
all_ok &= check("verdict detection 1000 (boundary)",
                ev.verdict_for(dict(good, detection_ms=1000)), "PASS")
all_ok &= check("verdict detection 1001",
                ev.verdict_for(dict(good, detection_ms=1001)), "FAIL")
all_ok &= check("verdict reconnect 2000 (boundary)",
                ev.verdict_for(dict(good, reconnect_ms=2000)), "PASS")
all_ok &= check("verdict reconnect 2001",
                ev.verdict_for(dict(good, reconnect_ms=2001)), "FAIL")
all_ok &= check("verdict lost 1",
                ev.verdict_for(dict(good, lost=1)), "FAIL")
all_ok &= check("verdict beats 4",
                ev.verdict_for(dict(good, beats_after=4)), "FAIL")
all_ok &= check("verdict detection None",
                ev.verdict_for(dict(good, detection_ms=None)), "FAIL")
all_ok &= check("verdict reconnect -1",
                ev.verdict_for(dict(good, reconnect_ms=-1)), "FAIL")
all_ok &= check("verdict lost None",
                ev.verdict_for(dict(good, lost=None)), "FAIL")
all_ok &= check("verdict beats None",
                ev.verdict_for(dict(good, beats_after=None)), "FAIL")

# criteria block states the fixed numbers.
c = ev.criteria_block()
all_ok &= check("criteria", c, {"detection_ms_max": 1000,
                                "reconnect_ms_max": 2000,
                                "lost_max": 0,
                                "beats_after_recovery_min": 5})

print("ALL OK" if all_ok else "FAILURES PRESENT")
sys.exit(0 if all_ok else 1)
