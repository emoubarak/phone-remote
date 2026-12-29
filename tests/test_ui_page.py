"""The served page: custom phone picker, SVG icons, neutral tokens, states and touch targets."""
import importlib.machinery
import importlib.util
import re
import unittest
from pathlib import Path

loader = importlib.machinery.SourceFileLoader("phone_remote_ui", str(Path(__file__).resolve().parent.parent / "phone-remote"))
pr = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(pr)


class UiPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = pr.render_page("http://127.0.0.1:8460")
        cls.css = re.search(r"<style>(.*?)</style>", cls.page, re.S).group(1)

    def test_no_native_select_or_visible_file_input(self):
        self.assertNotIn("<select", self.page)
        self.assertNotIn("type=\"file\"", self.page)

    def test_phone_picker_is_a_theme_matched_listbox_with_keyboard(self):
        for needed in ('id="phoneBtn"', 'role="combobox"', 'aria-haspopup="listbox"', 'aria-expanded="false"',
                       "phoneMenu = document.createElement('div')", "role", "listbox",
                       "e.key === 'ArrowDown'", "e.key === 'ArrowUp'", "e.key === 'Enter'",
                       "e.key === 'Escape'", "e.key === 'Tab'", "phoneMenuClose(true)"):
            self.assertIn(needed, self.page, needed)
        # selecting an option sends the phone id to the server
        self.assertIn("send({ t: 'select', id })", self.page)

    def test_icons_are_one_svg_sprite_at_16px_stroke(self):
        self.assertIn('<svg class="sprite"', self.page)
        self.assertIn("stroke-width:1.6", self.css)
        self.assertIn('class="i"', self.page)
        for glyph in ("✕", "⋯", "🔔", "▸", "✓", "⚡", "🚀", "✨"):
            self.assertNotIn(glyph, self.page)

    def test_ui_copy_has_no_em_dash_or_middot_chains(self):
        body = self.page.split("<body>", 1)[1]
        self.assertNotIn("—", body)
        self.assertNotIn(" · ", re.sub(r"<script>.*?</script>", "", body, flags=re.S))

    def test_tokens_cover_light_and_dark_neutral_ramp(self):
        for token in ("--bg:#fcfcfc", "--bg:#09090b", "--surface:#f1f1f2", "--surface:#121215",
                      "--bezel:#1b1b1f", "--phone-sh:none", "--action:#fafafa", "--action-ink:#09090b",
                      'font-family:"Geist"', 'font-family:"Geist Mono"'):
            self.assertIn(token, self.css, token)
        # theme set by an embedding dashboard
        self.assertIn(":root[data-theme=dark]", self.css)
        self.assertIn(":root:not([data-theme=light])", self.css)

    def test_nothing_below_12px(self):
        for m in re.finditer(r"font-size:\s*([^;}]+)", self.css):
            val = m.group(1)
            for px in re.findall(r"(\d+(?:\.\d+)?)px", val):
                self.assertGreaterEqual(float(px), 12, val)
            for px in re.findall(r"clamp\((\d+(?:\.\d+)?)px", val):
                self.assertGreaterEqual(float(px), 12, val)
        for m in re.finditer(r"font:\s*(?:\d+\s+)?(?:\d+(?:\.\d+)?px|clamp\((\d+(?:\.\d+)?)px)", self.css):
            if m.group(1):
                self.assertGreaterEqual(float(m.group(1)), 12, m.group(0))
            else:
                self.assertGreaterEqual(float(re.search(r"(\d+(?:\.\d+)?)px", m.group(0)).group(1)), 12, m.group(0))

    def test_overlay_states_carry_actions(self):
        for needed in ("No phone paired", "Pair a phone", "Retry", "Receiving the picture",
                       "is unreachable", "Not supported", "location.reload()"):
            self.assertIn(needed, self.page, needed)

    def test_touch_targets_are_44px_on_coarse_pointers(self):
        coarse = re.search(r"@media \(pointer:coarse\)\{(.*?)\n\}", self.css, re.S)
        self.assertIsNotNone(coarse)
        block = coarse.group(1)
        for sel in (".hbtn", ".pick", ".popt", ".ovbtn"):
            self.assertRegex(block, re.escape(sel) + r"\{[^}]*min-height:44px")
        self.assertIn("dialog input{min-height:44px}", self.css)
        self.assertIn("min-height:56px", self.css)
        self.assertIn("min-height:72px", self.css)

    def test_reduced_motion_and_hub_surface(self):
        self.assertIn("@media (prefers-reduced-motion:reduce)", self.css)
        self.assertIn(".in-hub header h1,.in-hub #installBtn{display:none}", self.css)


if __name__ == "__main__":
    unittest.main()
