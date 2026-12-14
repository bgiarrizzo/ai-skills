---
name: git-workflow
description: "Use when creating branches, writing commits, rebasing, pushing, or opening pull requests on Forgejo (code.giarrizzo.fr). Covers trunk-based branching, branch naming, Conventional Commits, history cleanup, and PR conventions."
license: MIT
metadata:
    author: Bruno Giarrizzo
    version: "1.2"
---

# Git workflow

How to branch, commit, update, and open pull requests in Bruno Giarrizzo's repositories.

> **Scope:** These conventions apply to every repository, all hosted on the self-hosted Forgejo instance
> (`code.giarrizzo.fr`). A repository's own `CONTRIBUTING.md`, `AGENTS.md`, or `CLAUDE.md` takes
> precedence when it says otherwise.

## Branching model (trunk-based)

- `main` is the trunk: always releasable, never committed to directly.
- Every change lives on a short-lived branch created from an up-to-date `main`, and reaches `main` through a pull
    request.
- Keep one topic per branch. If unrelated work appears, start another branch.

```bash
git switch main
git pull --ff-only
git switch -c feat/42-add-login
```

## Branch naming

Format: `<type>/<issue>-<short-description>`

- `<type>` is a Conventional Commits type (see below).
- `<issue>` is the Forgejo issue number, without `#`.
- `<short-description>` is lowercase English kebab-case, 2 to 5 words.
- Without an issue, drop the number: `<type>/<short-description>`.

Examples:

```text
feat/42-add-login
fix/108-sync-duplicate-households
chore/bump-mise-tasks
```

## Commits

Commits follow [Conventional Commits](https://www.conventionalcommits.org/). Releases are cut by go-semantic-release
from these messages, so the type decides the next version: get it right.

```text
<type>(<optional scope>): <subject>

<optional body: why the change was made>

<optional footers>
```

| Type | Use for | Release |
| ---- | ------- | ------- |
| `feat` | A new user-facing capability | minor |
| `fix` | A bug fix | patch |
| `perf` | A performance improvement | patch |
| `refactor` | Code change with no behaviour change | none |
| `docs` | Documentation only | none |
| `test` | Adding or fixing tests | none |
| `build` | Build system, dependencies | none |
| `ci` | CI configuration | none |
| `chore` | Maintenance, tooling, config | none |
| `revert` | Reverting a previous commit | depends |

**Rules:**

- Write the message in English.
- Subject: imperative mood, lowercase, no trailing period, 72 characters at most.
- Scope: the area touched (`sync`, `auth`, `mise`...), when it helps; omit it otherwise.
- Body: explain *why*, not *what*. Wrap at 72 columns.
- Breaking change: add `!` after the type/scope **and** a `BREAKING CHANGE:` footer describing the migration.
- Reference the issue in a footer when relevant: `Refs: #42`.
- Commits are GPG-signed (`commit.gpgsign=true`). Never pass `--no-gpg-sign`; if signing fails, stop and tell the
    user.
- Never bypass hooks with `--no-verify`. If a hook (hk, linters) fails, fix the cause and commit again.
- Stage files explicitly; review `git status` and `git diff --staged` before committing. Never commit secrets
    (`.env`, credentials, `*.tfvars`...).

## Keeping a branch up to date

Rebase on `main`; never merge `main` into a feature branch.

```bash
git fetch origin
git rebase origin/main
git push --force-with-lease
```

- Always use `--force-with-lease`, never plain `--force`.
- Never rewrite `main` or a branch someone else is pushing to.
- On conflicts, resolve them, `git add` the files, `git rebase --continue`. If a resolution is ambiguous, stop and
    ask.

## Cleaning up history

Before opening a PR, local history may be tidied:

- Fold "fixup", "wip", and "typo" commits into the commit they correct (`git commit --fixup <sha>`, then
    `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash origin/main`, since interactive editors are unavailable).
- Each remaining commit should be a coherent, Conventional Commits–compliant step.
- After a PR is open and reviewed, prefer adding commits over rewriting, so reviewers can follow the changes. The
    squash merge cleans up at the end anyway.

## Pull requests

### Title and description

- **Title:** in English, in Conventional Commits format, e.g. `fix(sync): remove duplicate households`. Since PRs are
    squash-merged, the title becomes the commit on `main` and drives the release: choose the type with care.
- **Description:** in French. It covers every change the branch carries, meaning every commit since it diverged
    from `main` (`git log origin/main..HEAD`), not just the last one.
- Close the related issue with a closing keyword in the description, e.g. `Fixes #42` or `Closes #42`.

### Using the repository's PR template

Every repository ships a `PULL_REQUEST_TEMPLATE.md`. The description MUST be built from it.

1. Find it, in this order: `.forgejo/`, `docs/`, then the repository root.
2. Read it in full, including the HTML comments: they hold instructions to follow before opening the PR (local
    checks to run, title format...). Run those checks and report any failure instead of opening the PR.
3. Fill in every section, keeping the template's headings and order unchanged. Write the content in French, even
    when the headings are in English.
4. Do not leave a section empty: write `N/A` when it does not apply.
5. Tick a checklist item (`- [x]`) only when it was actually verified; leave it unticked otherwise, and say why in
    the description.
6. Remove the guidance comments (`<!-- ... -->`) from the final description.

If no template is found, say so to the user, and fall back to these sections: `Pourquoi` (with `Fixes #<issue>`),
`Résumé`, `Changements cassants et risques`, `Comment tester`.

### Opening the PR

Push the branch, then open the PR with [forgejo-cli](https://codeberg.org/Cyborus/forgejo-cli) (`fj`):

```bash
git push -u origin HEAD
fj pr create --base main --body-file /path/to/body.md "feat(auth): add login"
```

- Write the body to a temporary file rather than inlining it, to keep Markdown intact.
- To open a draft, prefix the title with `WIP:`.
- If a PR already exists for the branch, push to update it; do not open a second one. Update its description if the
    scope changed.

### Merging

- PRs are integrated with **squash merge** only.
- Claude never merges a PR; the user does.
- After the merge, clean up locally:

```bash
git switch main
git pull --ff-only
git branch -D feat/42-add-login
git fetch --prune
```

## Checklist before opening a PR

- [ ] Branch is named `<type>/<issue>-<description>` and is rebased on `origin/main`.
- [ ] Every commit follows Conventional Commits, in English, and is signed.
- [ ] Hooks and linters pass; no `--no-verify`.
- [ ] No secrets or unrelated files are staged.
- [ ] PR title is English Conventional Commits; description is French and covers all commits.
- [ ] Description follows the repository's `PULL_REQUEST_TEMPLATE.md`, with every section filled.
- [ ] Description contains `Fixes #<issue>` or `Closes #<issue>` when an issue exists.
