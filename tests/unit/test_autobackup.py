#!/usr/bin/env python3
#
# Copyright (C) 2026 tebbi
# SPDX-License-Identifier: GPL-3.0-or-later
#
# imageroot/bin/autobackup: the scheduler decision (due / error backoff) and the
# silent reachability pre-check, without an iPhone. Plain Python, run from a
# checkout:  python3 tests/unit/test_autobackup.py

import importlib.machinery
import importlib.util
import os
import socket
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "imageroot", "pypkg"))  # for `import devreg`
AUTOBACKUP = os.path.join(HERE, "..", "..", "imageroot", "bin", "autobackup")


def load_autobackup():
    loader = importlib.machinery.SourceFileLoader("autobackup_under_test", AUTOBACKUP)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


ab = load_autobackup()
HOUR = 3600.0
CFG = {"interval": 24 * HOUR, "backoff_base": 6 * HOUR, "backoff_max": 12 * HOUR}


class BackoffDelay(unittest.TestCase):
    def test_doubles_from_the_base_and_is_capped(self):
        self.assertEqual(ab.backoff_delay(1, 6 * HOUR, 12 * HOUR), 6 * HOUR)
        self.assertEqual(ab.backoff_delay(2, 6 * HOUR, 12 * HOUR), 12 * HOUR)
        self.assertEqual(ab.backoff_delay(3, 6 * HOUR, 12 * HOUR), 12 * HOUR)  # capped
        self.assertEqual(ab.backoff_delay(9, 6 * HOUR, 12 * HOUR), 12 * HOUR)

    def test_missing_or_zero_count_is_treated_as_one(self):
        self.assertEqual(ab.backoff_delay(0, 6 * HOUR, 12 * HOUR), 6 * HOUR)
        self.assertEqual(ab.backoff_delay(None, 6 * HOUR, 12 * HOUR), 6 * HOUR)

    def test_a_large_count_never_overflows(self):
        self.assertEqual(ab.backoff_delay(1000, 6 * HOUR, 12 * HOUR), 12 * HOUR)


class AttemptDecision(unittest.TestCase):
    NOW = 1_000_000.0

    def decide(self, **dev):
        return ab.attempt_decision(dev, self.NOW, CFG)

    def test_opted_out_is_a_quiet_skip(self):
        self.assertEqual(self.decide(auto_backup=False, ip="1.2.3.4", last_backup=0), (False, ""))

    def test_no_ip_is_a_quiet_skip(self):
        self.assertEqual(self.decide(ip="", last_backup=0), (False, ""))
        self.assertEqual(self.decide(ip="  ", last_backup=0), (False, ""))

    def test_backed_up_recently_is_not_due(self):
        self.assertEqual(self.decide(ip="1.2.3.4", last_backup=self.NOW - HOUR), (False, ""))

    def test_due_and_healthy_proceeds(self):
        self.assertEqual(self.decide(ip="1.2.3.4", last_backup=self.NOW - 48 * HOUR, last_status="ok"), (True, ""))

    def test_never_attempted_proceeds(self):
        self.assertEqual(self.decide(ip="1.2.3.4", last_backup=0), (True, ""))

    def test_due_but_inside_the_error_backoff_window(self):
        proceed, reason = self.decide(ip="1.2.3.4", last_backup=0, last_status="failed",
                                      fail_count=1, last_attempt=self.NOW - 2 * HOUR)
        self.assertFalse(proceed)
        self.assertIn("error backoff", reason)

    def test_due_after_the_backoff_window_elapsed(self):
        proceed, reason = self.decide(ip="1.2.3.4", last_backup=0, last_status="failed",
                                      fail_count=1, last_attempt=self.NOW - 7 * HOUR)
        self.assertEqual((proceed, reason), (True, ""))

    def test_longer_backoff_after_more_failures(self):
        # two failures -> 12 h window: 7 h is not enough any more
        proceed, _ = self.decide(ip="1.2.3.4", last_backup=0, last_status="failed",
                                 fail_count=2, last_attempt=self.NOW - 7 * HOUR)
        self.assertFalse(proceed)


class Reachable(unittest.TestCase):
    def setUp(self):
        self.port = ab.LOCKDOWN_PORT
        self.addCleanup(setattr, ab, "LOCKDOWN_PORT", self.port)

    def test_true_when_the_port_accepts(self):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        self.addCleanup(srv.close)
        ab.LOCKDOWN_PORT = srv.getsockname()[1]
        self.assertTrue(ab.reachable("127.0.0.1", 2.0))

    def test_false_when_nothing_listens(self):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.bind(("127.0.0.1", 0))
        closed_port = srv.getsockname()[1]
        srv.close()
        ab.LOCKDOWN_PORT = closed_port
        self.assertFalse(ab.reachable("127.0.0.1", 1.0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
