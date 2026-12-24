"""Optional dashboard embedding (HUB_ORIGIN) and extra host names (--allow-host)."""
import importlib.machinery
import importlib.util
import unittest
from pathlib import Path
from types import SimpleNamespace

loader = importlib.machinery.SourceFileLoader("phone_remote_hub", str(Path(__file__).resolve().parent.parent / "phone-remote"))
pr = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(pr)


def get(host, path="/"):
    return pr.process_request(None, SimpleNamespace(path=path, headers={"Host": host}))


class HubAndHosts(unittest.TestCase):
    def setUp(self):
        self.saved = dict(pr.PAGE)
        pr.PAGE.update(https="https://pc.example.ts.net:8461", html="page", hosts=(), hubs=[])

    def tearDown(self):
        pr.PAGE.clear()
        pr.PAGE.update(self.saved)

    def test_hub_origins_keeps_only_origins(self):
        self.assertEqual(pr.hub_origins(""), [])
        self.assertEqual(pr.hub_origins(None), [])
        self.assertEqual(pr.hub_origins("https://dash.example.com/, http://localhost:8000"),
                         ["https://dash.example.com", "http://localhost:8000"])
        self.assertEqual(pr.hub_origins("javascript:alert(1) https://a.example/</script>"), [])

    def test_page_is_standalone_by_default(self):
        self.assertIn("const HUBS=[],", pr.render_page("u"))

    def test_page_carries_the_configured_hub(self):
        pr.PAGE["hubs"] = ["https://dash.example.com"]
        page = pr.render_page("u")
        self.assertIn('const HUBS=["https://dash.example.com"],', page)
        self.assertNotIn("__HUB_ORIGINS__", page)

    def test_extra_host_names_are_served(self):
        self.assertEqual(get("app.example.ts.net").status_code, 302)
        pr.PAGE["hosts"] = ("app.example.ts.net",)
        self.assertEqual(get("app.example.ts.net").status_code, 200)
        self.assertEqual(get("other.example.ts.net").status_code, 302)


if __name__ == "__main__":
    unittest.main()
