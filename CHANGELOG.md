# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2026-12-17

### Added

- Add browser layout tests that open the built theme in Chrome at ten window
  widths ([#32]).
- Add a `Makefile` with the checks that CI runs, `CHANGELOG.md`, `RELEASING.md`,
  `SECURITY.md` and `CONTRIBUTING.md` ([#33]).
- Add actionlint, zizmor, detect-secrets and codespell to the pre-commit checks
  ([#33]).

### Changed

- Require Python 3.11 or newer. The tests now run on Python 3.11 through 3.14 ([#33]).
- Rename the `dar_gray` theme option to `dark_gray`. Sites that set `dar_gray`
  in `html_theme_options` need to rename it ([#32]).
- Use one set of breakpoints in the stylesheet. The 875 pixel width no longer
  overlaps itself ([#32]).
- Rewrite the README to start with the quick start and the `init` command
  ([#32]).
- Turn off uv caching and stop checkout from keeping credentials in CI ([#33]).

### Fixed

- Load the Libre Franklin and IBM Plex Mono web fonts. Their `@import` lines came
  after other rules, so browsers ignored them ([#32]).
- Fix typos in the tutorial documentation ([#33]).

### Removed

- Remove the unused Yahoo grid CSS and unused grid columns ([#32]).
- Remove the unused `exceptiongroup` dependency ([#32]).

## [0.1.12] - 2026-12-17

### Fixed

- Keep the main content the same width as the header, and centered, on screens
  876 to 975 pixels wide ([#30], [#31]).

## [0.1.11] - 2026-12-16

### Added

- Style Sphinx autodoc API reference objects ([#29]).

## [0.1.10] - 2026-08-28

### Fixed

- Fix the release workflow so a pushed tag publishes to PyPI ([#22]).

## [0.1.9] - 2026-08-28

### Added

- Add a responsive top navigation with a menu for small screens ([#21]).

## [0.1.8] - 2026-08-25

### Changed

- Simplify adopting the theme with the `palewire` Sphinx extension and the
  `sphinx-palewire-theme init` command.

## [0.1.7] - 2026-08-25

### Changed

- Modernize the Sphinx configuration and the link checks.

## [0.1.6] - 2026-08-25

### Added

- Allow publishing a release by hand from the Actions tab.

### Security

- Harden the repository automation.

Earlier releases are listed on the
[GitHub Releases page](https://github.com/palewire/sphinx-palewire-theme/releases).

[Unreleased]: https://github.com/palewire/sphinx-palewire-theme/compare/0.2.0...HEAD
[0.2.0]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.12...0.2.0
[0.1.12]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.11...0.1.12
[0.1.11]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.10...0.1.11
[0.1.10]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.9...0.1.10
[0.1.9]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.8...0.1.9
[0.1.8]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.7...0.1.8
[0.1.7]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.6...0.1.7
[0.1.6]: https://github.com/palewire/sphinx-palewire-theme/compare/0.1.5...0.1.6
[#33]: https://github.com/palewire/sphinx-palewire-theme/pull/33
[#32]: https://github.com/palewire/sphinx-palewire-theme/pull/32
[#31]: https://github.com/palewire/sphinx-palewire-theme/pull/31
[#30]: https://github.com/palewire/sphinx-palewire-theme/issues/30
[#29]: https://github.com/palewire/sphinx-palewire-theme/pull/29
[#22]: https://github.com/palewire/sphinx-palewire-theme/pull/22
[#21]: https://github.com/palewire/sphinx-palewire-theme/pull/21
