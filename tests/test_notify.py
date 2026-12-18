"""hv's notify step: once per wait, only after NOTIFY_AFTER, only when away.

    python3 -m unittest discover -s tests
"""
import importlib.machinery
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourceFileLoader("hv", os.path.join(HERE, "..", "hv"))
spec = importlib.util.spec_from_loader("hv", loader)
hv = importlib.util.module_from_spec(spec)
loader.exec_module(hv)


def pane(pid, status, agent="claude"):
    return {"pane_id": pid, "tab_id": "w1:t1", "agent": agent, "agent_status": status, "where": "space / tab"}


class NotifyTest(unittest.TestCase):
    def setUp(self):
        hv.WAITING.clear()
        hv.NOTIFY_AFTER = 60
        self.sent = []
        self.is_away = True
        hv.notify = lambda p: self.sent.append(p["pane_id"])
        hv.away = lambda: self.is_away
        hv.spawn = lambda fn, *args: fn(*args)

    def test_once_after_the_wait_and_again_on_the_next_wait(self):
        hv.notify_waiting([pane("p1", "blocked")], now=0)
        hv.notify_waiting([pane("p1", "blocked")], now=59)
        self.assertEqual(self.sent, [])
        hv.notify_waiting([pane("p1", "blocked")], now=60)
        hv.notify_waiting([pane("p1", "blocked")], now=200)
        self.assertEqual(self.sent, ["p1"])
        hv.notify_waiting([pane("p1", "working")], now=210)  # answered
        hv.notify_waiting([pane("p1", "blocked")], now=220)
        hv.notify_waiting([pane("p1", "blocked")], now=281)
        self.assertEqual(self.sent, ["p1", "p1"])

    def test_not_while_you_are_there_but_once_you_leave(self):
        self.is_away = False
        hv.notify_waiting([pane("p1", "blocked")], now=0)
        hv.notify_waiting([pane("p1", "blocked")], now=120)
        self.assertEqual(self.sent, [])
        self.is_away = True
        hv.notify_waiting([pane("p1", "blocked")], now=125)
        self.assertEqual(self.sent, ["p1"])

    def test_only_blocked_agents_and_off_switch(self):
        hv.notify_waiting([pane("p1", "done"), pane("p2", "blocked", agent=None), pane("p3", "working")], now=0)
        hv.notify_waiting([pane("p1", "done"), pane("p2", "blocked", agent=None), pane("p3", "working")], now=999)
        self.assertEqual(self.sent, [])
        hv.NOTIFY_AFTER = 0
        hv.notify_waiting([pane("p4", "blocked")], now=0)
        hv.notify_waiting([pane("p4", "blocked")], now=999)
        self.assertEqual(self.sent, [])


if __name__ == "__main__":
    unittest.main()
