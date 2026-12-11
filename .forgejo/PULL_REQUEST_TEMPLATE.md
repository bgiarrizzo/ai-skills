# Pull Request

<!--

Before opening this PR:

- Name the PR with a Conventional Commits prefix: go-semantic-release derives
    the version from it on `main`.
    - `feat!:` or a `BREAKING CHANGE:` footer for a breaking change (major)
    - `feat:` new feature (minor)
    - `fix:` bug fix (patch)
    - `docs:`, `refactor:`, `test:`, `ci:`, `chore:`, `perf:` (no release)
    - See https://www.conventionalcommits.org/en/v1.0.0/
- Be sure to run the checks locally:
    - `mise run lint:all`
    - `mise run hk:pre-commit --all`
    - the test suite, with a coverage of 80% or more
- Test the change in a development environment.

-->

## Why

- Fixes #<!-- issue -->
- <!-- The problem, and why this solution. -->

## Summary

<!-- Every change, one line each, with the file or module.
Include config, dependencies, migrations and CI changes. -->

- Added:
- Changed:
- Removed:
- Fixed:

## Breaking changes and risks

`N/A`, if nothing breaks, or what breaks, how to migrate, how to roll back.

## How to test

1.

## Checklist

- [ ] Docs updated
- [ ] Tests and `mise run lint:all` pass
- [ ] Changes above match `git diff main --stat`
- [ ] Commit message follows Conventional Commits
- [ ] PR description follows the template
- [ ] All checks pass
