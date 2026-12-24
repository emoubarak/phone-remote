"""The common verbs, in a throwaway HOME with fake systemctl, tailscale and adb."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Cli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        fake = self.home / "fake"
        fake.mkdir()
        self.log = self.home / "calls"
        for name in ("systemctl", "tailscale", "adb"):
            (fake / name).write_text(f'#!/bin/sh\necho "{name} $*" >> "{self.log}"\n')
            (fake / name).chmod(0o755)
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(("XDG_", "PHONE_REMOTE_", "HUB_ORIGIN"))}
        self.env.update(HOME=str(self.home), PATH=f"{fake}{os.pathsep}{self.env['PATH']}")
        self.unit = self.home / ".config/systemd/user/phone-remote.service"
        self.config = self.home / ".config/phone-remote/config.toml"

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args, **env):
        return subprocess.run([sys.executable, str(ROOT / "phone-remote"), *args], capture_output=True, text=True,
                              env={**self.env, **env})

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_plain_install_enables_and_exposes_nothing(self):
        self.assertEqual(self.run_tool("install").returncode, 0)
        self.run_tool("doctor")
        self.assertEqual(self.calls(), ["systemctl --user daemon-reload"])

    def test_tailscale_only_on_request(self):
        self.run_tool("install", "--enable")
        self.assertFalse([c for c in self.calls() if c.startswith("tailscale")])
        self.run_tool("install", "--enable", "--tailscale")
        self.assertTrue([c for c in self.calls() if c.startswith("tailscale serve")])

    def test_a_unit_of_the_owner_is_never_touched(self):
        self.unit.parent.mkdir(parents=True)
        self.unit.write_text("mine\n")
        self.run_tool("install")
        self.run_tool("uninstall")
        self.assertEqual(self.unit.read_text(), "mine\n")

    def test_option_then_environment_then_file(self):
        self.run_tool("install")
        self.config.write_text('port = 9000\nallow_host = "file.example"\n')
        shown = json.loads(self.run_tool("config").stdout)
        self.assertEqual((shown["port"], shown["https_port"], shown["allow_host"]), (9000, 9001, "file.example"))
        shown = json.loads(self.run_tool("config", "--port", "7000", PHONE_REMOTE_HOSTS="env.example").stdout)
        self.assertEqual((shown["port"], shown["allow_host"]), (7000, "env.example"))

    def test_the_unit_does_not_freeze_the_file_settings(self):
        self.run_tool("install")
        self.config.write_text('port = 9000\npublic_url = "https://file.example"\n')
        self.run_tool("install")
        self.assertNotIn("--port", self.unit.read_text())
        self.assertNotIn("--public-url", self.unit.read_text())
        self.run_tool("install", "--port", "7000")
        self.assertIn("--port 7000", self.unit.read_text())

    def test_json_outputs_and_bad_config(self):
        self.assertIn("name", json.loads(self.run_tool("doctor", "--json").stdout)[0])
        self.assertEqual(json.loads(self.run_tool("status", "--json").stdout)["tool"], "phone-remote")
        self.run_tool("install")
        self.config.write_text("nope = 1\n")
        self.assertEqual(self.run_tool("config").returncode, 2)


if __name__ == "__main__":
    unittest.main()
