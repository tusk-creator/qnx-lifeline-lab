#!/usr/bin/env python3
"""Probe resmgr /dev/lifeline secara terisolasi (bukan bagian dari verify)."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "host"))
from lifeline_lab import QemuSession, RE_SERVER_READY, RE_CLIENT_READY

sess = QemuSession("/tmp/probe-resmgr.log")
sess.start()
try:
    m, idx = sess.wait_for(RE_SERVER_READY, 120)
    print("server ready:", bool(m))
    m, idx = sess.wait_for(RE_CLIENT_READY, 30, since=idx)
    print("client ready:", bool(m))
    time.sleep(2)
    sess.send("ls -l /dev/lifeline")
    time.sleep(2)
    sess.send("cat /dev/lifeline; echo CAT_RC=$?")
    time.sleep(2)
    sess.send("cat /dev/lifeline | od -c | head -5")
    time.sleep(2)
    sess.send("pidin -p lifeline_server")
    time.sleep(2)
    with sess.lock:
        for _, ln in sess.lines:
            print(repr(ln))
finally:
    sess.stop()
