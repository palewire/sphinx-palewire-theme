# Releasing

This project follows [Semantic Versioning](https://semver.org/) and [Keep a
Changelog](https://keepachangelog.com/en/1.1.0/). Package versions come from
Git tags through `setuptools-scm`; do not edit a version file.

## Release checklist

- [ ] Run `make verify`. It runs the checks, tests, documentation build, package
      build and a clean install test.
- [ ] Review `CHANGELOG.md`. Move the `Unreleased` entries into a new section
      with the version and today's date, and update the links at the bottom.
- [ ] Choose a major, minor or patch version. While the version is below 1.0, use
      a minor version for changes that could break existing sites.
- [ ] Get explicit human approval for the version and the release.
- [ ] Open a pull request with the changelog change, wait for CI, and merge it.
- [ ] With explicit human approval, tag the merge commit with the exact version
      (no `v` prefix). Pushing the tag publishes the package to PyPI.
- [ ] Confirm the release workflow finished and PyPI shows the new version.
- [ ] Create the GitHub Release from the existing tag (see below).

## Tagging

```sh
VERSION=0.2.0
git fetch origin
EXPECTED_COMMIT=$(git rev-parse origin/main)
git tag "$VERSION" "$EXPECTED_COMMIT"
git push origin "$VERSION"
```

Then watch the release workflow:

```sh
gh run watch --exit-status
```

## GitHub Release

Create the GitHub Release only after the package has been published. Use the
notes from the matching `CHANGELOG.md` section, and use the existing tag instead
of creating a new one:

```sh
gh release create "$VERSION" \
  --verify-tag \
  --title "$VERSION" \
  --notes-file /path/to/release-notes.md
```

Check that the release is public and points at the expected commit:

```sh
test "$(gh release view "$VERSION" --json isDraft,isPrerelease \
  --jq '(.isDraft == false and .isPrerelease == false)')" = "true"
test "$(git rev-parse "${VERSION}^{commit}")" = "$EXPECTED_COMMIT"
```

## Agent boundaries

Agents may update release documentation and run the checks above. They must not
create tags, GitHub Releases or package publications without explicit human
approval.
