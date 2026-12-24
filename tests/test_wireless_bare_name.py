"""A bare mDNS name ("adb-<serial>-xxxx", without the "._adb-tls-connect._tcp" suffix) counts as wireless debugging
everywhere, and an adb failure in arm_wifi does not kill the manager thread."""
import importlib.util
import os
import subprocess
import threading
import types
import unittest
from unittest import mock

from importlib.machinery import SourceFileLoader

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_loader(
    "phone_remote", SourceFileLoader("phone_remote", os.path.join(HERE, "..", "phone-remote")))
pr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pr)

BARE = "adb-SERIAL1234-AbCdEf"  # fake name, as adb lists a phone without the mDNS suffix


def proc(stdout=b"", returncode=0):
    return types.SimpleNamespace(stdout=stdout, returncode=returncode)


class IsWireless(unittest.TestCase):
    def test_bare_mdns_name_is_wireless(self):
        self.assertTrue(hasattr(pr, "is_wireless"), "one function must decide what is wireless (mDNS)")
        self.assertTrue(pr.is_wireless(BARE))
        self.assertTrue(pr.is_wireless(BARE + "._adb-tls-connect._tcp"))
        self.assertTrue(pr.is_wireless("192.0.2.20:41235"))
        self.assertFalse(pr.is_wireless("SERIAL1234"))  # USB cable

    def test_transport_rank_ranks_bare_name_after_cable(self):
        self.assertGreater(pr.transport_rank(BARE), pr.transport_rank("SERIAL1234"))
        self.assertEqual(pr.transport_rank(BARE)[0], True)  # wireless: not a cable

    def test_functions_share_is_wireless(self):
        import inspect
        for fn in (pr.transport_rank, pr.arm_wifi, pr.sync_registry, pr.remember, pr.keep_armed):
            self.assertIn("is_wireless", inspect.getsource(fn), f"{fn.__name__} does not use is_wireless")


class ArmWifi(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def fake_adb(serial, *args, timeout=20):
            self.calls.append((serial, args, timeout))
            if args[:2] == ("shell", "getprop"):
                return proc(b"5556\n")  # TCP port not switched yet
            if args[0] == "tcpip":
                return proc(b"")
            if args[0] == "wait-for-usb-device":
                # if taken for a cable: adb waits 15 s then raises
                raise subprocess.TimeoutExpired("adb wait-for-usb-device", timeout)
            return proc(b"")

        self.stack = mock.patch.object(pr, "adb", fake_adb), \
            mock.patch.object(pr, "adb_connect_wifi", lambda args: True), \
            mock.patch.object(pr, "log", lambda msg: None), \
            mock.patch.object(pr.time, "sleep")
        for p in self.stack:
            p.start()

    def tearDown(self):
        for p in self.stack:
            p.stop()

    def test_bare_name_is_treated_as_wireless(self):
        pr.arm_wifi(BARE)  # must not raise TimeoutExpired (wait-for-usb-device)
        self.assertNotIn("wait-for-usb-device", [a[1][0] for a in self.calls])
        self.assertIn("tcpip", [a[1][0] for a in self.calls])


class Manager(unittest.TestCase):
    def test_survives_adb_failure_from_find_device_or_arm_wifi(self):
        class FakeHub:
            def __init__(self):
                self.viewers = threading.Event()
                self.viewers.set()
                self.switch = threading.Event()
                self.states = []

            def set_state(self, **kw):
                self.states.append(kw)

        hub = FakeHub()
        sessions, finds = [], []

        def find_device(wanted=None, args=None):
            finds.append(1)
            if len(finds) == 1:
                raise subprocess.TimeoutExpired("adb devices", 20)  # adb failure
            return BARE, None

        def run_session(serial, args):
            sessions.append(serial)
            if len(sessions) == 1:
                raise RuntimeError("session over")
            raise SystemExit   # ends the thread: left running, it would meet the real adb once the mocks are gone

        with mock.patch.object(pr, "HUB", hub), \
             mock.patch.object(pr, "find_device", find_device), \
             mock.patch.object(pr, "arm_wifi", lambda s: False), \
             mock.patch.object(pr, "run_session", run_session), \
             mock.patch.object(pr, "log", lambda msg: None), \
             mock.patch.object(pr.time, "sleep"):
            t = threading.Thread(target=pr.manager, args=(types.SimpleNamespace(device=None),), daemon=True)
            t.start()
            t.join(10)
            self.assertFalse(t.is_alive(), "the manager never reached a second session")
        self.assertEqual(sessions, [BARE, BARE])   # it survived the adb failure, then a failed session


class HostCheck(unittest.TestCase):
    def setUp(self):
        self.page = dict(pr.PAGE)
        self.patch = mock.patch.object(pr, "tailnet_url", lambda port: "")
        self.patch.start()
        pr.PAGE.update(html="", https="", public="", local=8460)

    def tearDown(self):
        self.patch.stop()
        pr.PAGE.clear()
        pr.PAGE.update(self.page)

    def get(self, host, path="/"):
        return pr.process_request(None, types.SimpleNamespace(path=path, headers={"Host": host}))

    def test_localhost_is_served_and_unknown_hosts_are_refused(self):
        self.assertEqual(self.get("127.0.0.1:8460").status_code, 200)
        self.assertEqual(self.get("[::1]:8460").status_code, 200)
        self.assertEqual(self.get("attacker.example:8460").status_code, 403)

    def test_public_url_is_served_and_other_names_are_redirected_to_it(self):
        pr.PAGE["public"] = "https://phones.example.org"
        self.assertEqual(self.get("phones.example.org").status_code, 200)
        r = self.get("myhost:8460")
        self.assertEqual((r.status_code, r.headers["Location"]), (302, "https://phones.example.org/"))


if __name__ == "__main__":
    unittest.main()