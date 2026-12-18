"""Tests for the theme package registration and rendered layouts."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from click.testing import CliRunner

from palewire import setup
from palewire.cli import main

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class ThemeRegistrationTests(unittest.TestCase):
    """Verify Sphinx can discover and register the theme."""

    def test_setup_registers_theme_and_declares_parallel_safety(self) -> None:
        app = Mock()

        metadata = setup(app)

        app.add_html_theme.assert_called_once_with(
            "palewire", str(REPOSITORY_ROOT / "palewire")
        )
        self.assertEqual(
            metadata, {"parallel_read_safe": True, "parallel_write_safe": True}
        )


class ThemeLayoutTests(unittest.TestCase):
    """Verify both supported layouts can render from a minimal project."""

    def test_narrow_layout_builds_without_sidebar(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            project_directory = Path(temporary_directory)
            (project_directory / "conf.py").write_text(
                "\n".join(
                    [
                        "from pathlib import Path",
                        f"html_theme_path = [{str(REPOSITORY_ROOT)!r}]",
                        'html_theme = "palewire"',
                        'html_theme_options = {"nosidebar": True}',
                    ]
                )
            )
            (project_directory / "index.rst").write_text(
                "Narrow layout\n=============\n\nA buildable page."
            )
            output_directory = project_directory / "_build"

            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "sphinx",
                    "-W",
                    "-b",
                    "html",
                    str(project_directory),
                    str(output_directory),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            page = (output_directory / "index.html").read_text()

        self.assertIn('class="document narrow"', page)
        self.assertNotIn('class="sphinxsidebar"', page)
        self.assertIn('class="desktop-nav"', page)
        self.assertIn('class="nav-menu-toggle"', page)
        self.assertIn('popovertarget="mobile-nav-links"', page)
        self.assertIn('id="mobile-nav-links" class="nav-drawer" popover', page)
        self.assertIn('popovertargetaction="hide"', page)
        self.assertIn('href="https://palewi.re/guides/"', page)


class ThemeApiReferenceTests(unittest.TestCase):
    """Verify autodoc objects render and pick up the theme's API styles."""

    def test_autodoc_objects_get_signature_and_field_list_styles(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            project_directory = Path(temporary_directory)
            (project_directory / "conf.py").write_text(
                "\n".join(
                    [
                        "import sys",
                        "from pathlib import Path",
                        "sys.path.insert(0, str(Path(__file__).parent))",
                        f"html_theme_path = [{str(REPOSITORY_ROOT)!r}]",
                        'html_theme = "palewire"',
                        'extensions = ["sphinx.ext.autodoc", "sphinx.ext.napoleon"]',
                    ]
                )
            )
            (project_directory / "example.py").write_text(
                "\n".join(
                    [
                        "class Loader:",
                        '    """Load a file."""',
                        "",
                        "    def save(self, silent: bool = False) -> int:",
                        '        """Save the file.',
                        "",
                        "        Args:",
                        "            silent: Whether to hide messages.",
                        "",
                        "        Returns:",
                        "            The number of rows saved.",
                        '        """',
                        "        return 0",
                    ]
                )
            )
            (project_directory / "index.rst").write_text(
                "API\n===\n\n.. autoclass:: example.Loader\n   :members:\n"
            )
            output_directory = project_directory / "_build"

            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "sphinx",
                    "-W",
                    "-b",
                    "html",
                    str(project_directory),
                    str(output_directory),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            page = (output_directory / "index.html").read_text()
            stylesheet = (output_directory / "_static" / "palewire.css").read_text()

        self.assertIn('<dl class="py class">', page)
        self.assertIn('<dl class="py method">', page)
        self.assertIn('<dl class="field-list simple">', page)
        self.assertIn("dl.py > dt", stylesheet)
        self.assertIn("dl.field-list", stylesheet)


class ThemeMediumWidthTests(unittest.TestCase):
    """Verify the main content stays aligned with the header at medium widths."""

    def test_main_content_matches_header_width_between_breakpoints(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            project_directory = Path(temporary_directory) / "project"
            output_directory = Path(temporary_directory) / "output"
            project_directory.mkdir()
            (project_directory / "conf.py").write_text(
                "\n".join(
                    [
                        f"html_theme_path = [{str(REPOSITORY_ROOT)!r}]",
                        'html_theme = "palewire"',
                        'html_theme_options = {"nosidebar": True}',
                    ]
                )
            )
            (project_directory / "index.rst").write_text("Title\n=====\n\nBody.\n")
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "sphinx",
                    "-W",
                    "-b",
                    "html",
                    str(project_directory),
                    str(output_directory),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            stylesheet = (output_directory / "_static" / "palewire.css").read_text()

        self.assertIn(
            "@media screen and (min-width: 876px) and (max-width: 975px)", stylesheet
        )
        self.assertIn("div.document div.bodywrapper", stylesheet)


class ThemeInitializerTests(unittest.TestCase):
    """Verify the starter configuration command."""

    def test_initializer_writes_a_minimal_configuration(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            configuration_path = Path(temporary_directory) / "conf.py"

            result = CliRunner().invoke(
                main,
                [
                    "init",
                    "--project",
                    "Example site",
                    "--author",
                    "Example author",
                    "--base-url",
                    "https://palewi.re/docs/example",
                    "--layout",
                    "narrow",
                    "--navigation",
                    "minimal",
                    "--path",
                    str(configuration_path),
                ],
            )

            configuration = configuration_path.read_text()
            (configuration_path.parent / "index.rst").write_text(
                "Starter site\n============\n\nA buildable page."
            )
            output_directory = configuration_path.parent / "_build"
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "sphinx",
                    "-W",
                    "-b",
                    "html",
                    str(configuration_path.parent),
                    str(output_directory),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            page = (output_directory / "index.html").read_text()

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn('extensions = ["palewire"]', configuration)
        self.assertIn('html_baseurl = "https://palewi.re/docs/example/"', configuration)
        self.assertIn('palewire_layout = "narrow"', configuration)
        self.assertIn('palewire_navigation = "minimal"', configuration)
        self.assertIn('class="document narrow"', page)
        self.assertNotIn('class="sphinxsidebar"', page)
        self.assertIn(
            'rel="canonical" href="https://palewi.re/docs/example/index.html"', page
        )


if __name__ == "__main__":
    unittest.main()
