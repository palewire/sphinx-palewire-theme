"""Layout tests that load the built theme in a real browser.

These tests need Playwright and Google Chrome. They are skipped when the
browser is not available.
"""

import functools
import http.server
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from typing import ClassVar

try:
    from playwright.sync_api import Browser, Playwright, sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
WIDE_FIXTURE = REPOSITORY_ROOT / "tests" / "fixtures" / "sidebar"
NARROW_CONFIG = f"""
html_theme_path = [{str(REPOSITORY_ROOT)!r}]
html_theme = "palewire"
html_theme_options = {{"nosidebar": True}}
html_sidebars = {{"**": []}}
"""
VIEWPORT_WIDTHS = [375, 600, 800, 875, 876, 928, 975, 976, 1100, 1400]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serve files without writing a log line for every request."""

    def log_message(self, format: str, *args: object) -> None:
        """Ignore request logging."""


class BrowserTestCase(unittest.TestCase):
    """Build two small sites, serve them locally and open pages in Chrome.

    Attributes:
        urls: Base URL of each built site, keyed by "wide" and "narrow".
        servers: Local web servers started for the built sites.
    """

    playwright: ClassVar["Playwright"]
    browser: ClassVar["Browser"]
    urls: ClassVar[dict[str, str]]
    servers: ClassVar[list[http.server.ThreadingHTTPServer]]
    temporary_directory: ClassVar[tempfile.TemporaryDirectory]

    @classmethod
    def setUpClass(cls) -> None:
        """Build the sites, start the servers and launch the browser."""
        if sync_playwright is None:
            raise unittest.SkipTest("Playwright is not installed")
        cls.playwright = sync_playwright().start()
        try:
            cls.browser = cls.playwright.chromium.launch(channel="chrome")
        except Exception as error:
            cls.playwright.stop()
            raise unittest.SkipTest(f"Chrome is not available: {error}")

        cls.temporary_directory = tempfile.TemporaryDirectory()
        root = Path(cls.temporary_directory.name)
        narrow_source = root / "narrow-source"
        narrow_source.mkdir()
        (narrow_source / "conf.py").write_text(NARROW_CONFIG)
        (narrow_source / "index.rst").write_text(
            "Title\n=====\n\nSome body text.\n\n"
            ".. code-block:: python\n\n    print(1)\n"
        )
        cls.urls = {}
        cls.servers = []
        for name, source in [("wide", WIDE_FIXTURE), ("narrow", narrow_source)]:
            output = root / name
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "sphinx",
                    "-b",
                    "html",
                    str(source),
                    str(output),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            handler = functools.partial(QuietHandler, directory=str(output))
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            cls.servers.append(server)
            cls.urls[name] = f"http://127.0.0.1:{server.server_port}/"

    @classmethod
    def tearDownClass(cls) -> None:
        """Stop the servers and close the browser."""
        for server in cls.servers:
            server.shutdown()
            server.server_close()
        cls.browser.close()
        cls.playwright.stop()
        cls.temporary_directory.cleanup()

    def open_page(self, site: str, page_name: str, width: int):
        """Open a page at a given viewport width.

        Args:
            site: Either "wide" or "narrow".
            page_name: File name of the page, such as "index.html".
            width: Viewport width in CSS pixels.

        Returns:
            The loaded Playwright page. External requests such as web fonts
            are blocked so the tests do not depend on the network.
        """
        page = self.browser.new_page(viewport={"width": width, "height": 900})
        self.addCleanup(page.close)
        base = self.urls[site]
        page.route(
            "**/*",
            lambda route: (
                route.continue_()
                if route.request.url.startswith(base)
                else route.abort()
            ),
        )
        page.goto(base + page_name)
        return page


class LayoutTests(BrowserTestCase):
    """Check the page layout at many window widths."""

    def test_page_never_scrolls_sideways(self) -> None:
        for site, page_name in [("wide", "guide.html"), ("narrow", "index.html")]:
            for width in VIEWPORT_WIDTHS:
                with self.subTest(site=site, width=width):
                    page = self.open_page(site, page_name, width)
                    scroll_width = page.evaluate("document.documentElement.scrollWidth")
                    self.assertLessEqual(scroll_width, width)

    def test_main_content_lines_up_with_the_header(self) -> None:
        """The header row and the main content should start at the same place."""
        for width in [876, 900, 928, 975, 1100, 1400]:
            with self.subTest(width=width):
                page = self.open_page("narrow", "index.html", width)
                header = page.locator(".nav .row").bounding_box()
                body = page.locator("div.body").bounding_box()
                self.assertIsNotNone(header)
                self.assertIsNotNone(body)
                self.assertAlmostEqual(header["x"], body["x"], delta=1)
                self.assertAlmostEqual(header["width"], body["width"], delta=1)

    def test_main_content_has_room_at_the_edges_on_small_screens(self) -> None:
        for width in [375, 600, 800, 875]:
            with self.subTest(width=width):
                page = self.open_page("narrow", "index.html", width)
                text = page.locator("div.body p").first.bounding_box()
                self.assertIsNotNone(text)
                self.assertGreaterEqual(text["x"], 15)
                self.assertLessEqual(text["x"] + text["width"], width - 15)

    def test_sidebar_shows_only_on_wide_screens(self) -> None:
        for width, visible in [(800, False), (975, False), (976, True), (1400, True)]:
            with self.subTest(width=width):
                page = self.open_page("wide", "guide.html", width)
                self.assertEqual(
                    page.locator("div.sphinxsidebar").is_visible(), visible
                )

    def test_menu_button_shows_only_on_small_screens(self) -> None:
        for width, visible in [
            (375, True),
            (550, True),
            (551, False),
            (875, False),
            (1100, False),
        ]:
            with self.subTest(width=width):
                page = self.open_page("narrow", "index.html", width)
                button = page.locator(".nav-menu-toggle")
                self.assertEqual(button.is_visible(), visible)
                links = page.locator(".nav .desktop-nav")
                self.assertEqual(links.is_visible(), not visible)


class StylesheetTests(BrowserTestCase):
    """Check that the browser accepts the stylesheet as written."""

    def test_font_imports_are_accepted(self) -> None:
        """Browsers drop an @import that comes after other rules."""
        page = self.open_page("narrow", "index.html", 1100)
        imports = page.evaluate(
            """() => {
                const sheet = [...document.styleSheets].find(
                    (s) => s.href && s.href.includes("palewire.css"));
                return [...sheet.cssRules]
                    .filter((r) => r instanceof CSSImportRule)
                    .map((r) => r.href);
            }"""
        )
        joined = " ".join(imports)
        self.assertIn("Libre+Franklin", joined)
        self.assertIn("IBM+Plex+Mono", joined)


if __name__ == "__main__":
    unittest.main()
