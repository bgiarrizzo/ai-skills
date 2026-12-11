---
name: documentation
description: "Use when writing or maintaining documentation, READMEs, ADRs, architecture pages, or Markdown-linted content in this repository using the Diátaxis framework."
license: MIT
metadata:
    author: Bruno Giarrizzo
    version: "1.1"
---

# Documentation conventions

Guidance for writing and maintaining the documentation in the Budget Companion repository.

> **Scope:** Documentation lives under `docs/`, `notes/`, and the root `README.md` or `AGENTS.md`.
> From a documentation-only task, do not modify anything outside `docs/`, `notes/`, `README.md`, or `AGENTS.md`; however, a feature task that updates implementation MUST also update the relevant documentation files simultaneously.

## Structure (Diátaxis Framework)

The documentation strictly follows the [Diátaxis](https://diataxis.fr/) model. Place each new page in the section that matches the reader's intent.

Here is how the Budget Companion core documents map to this structure:

| Folder | Purpose | Writing mode | Core Files Included |
| ------ | ------- | ------------ | ------------------- |
| `docs/getting-started/` | First-run setup and onboarding | Learning-oriented, numbered steps | `SETUP.md` |
| `docs/guides/` | How-to recipes for specific developer tasks (e.g., adding a language, creating a new SwiftData entity) | Task-oriented, imperative steps | |
| `docs/reference/` | API, feature scopes, tech stack, product rules | Information-oriented, factual | `FEATURES.md`, `APP.md`, `STACK.md` |
| `docs/architecture/` | Design explanations, folder layouts, and ADRs | Understanding-oriented | `ARCHITECTURE.md`, `ADR/` |

**Rules:**

- Every folder MUST have a `README.md` that serves as its landing page and links to its pages.
- Add new pages to the parent `README.md` index so they are discoverable.
- Keep one `# H1` per file, matching the page's topic.

## Frontmatter requirement

Every Markdown file in `docs/` and `notes/` MUST start with a YAML frontmatter block. When updating an existing file, always update the `update_date`.

```yaml
---
title: "Document Title"
filename: "FILENAME.md"
description: "Short description of the file's purpose."
creation_date: YYYY-MM-DD
update_date: YYYY-MM-DD
category: architecture | product | engineering | meta
author: Bruno Giarrizzo
status: draft | active
---

```

## Writing style

- Write in clear, plain English (English is the default language of the project).
- Explain the *why* for design choices; state *what is* for reference material.
- Do not duplicate content — link to the single source of truth instead (e.g., "See [ARCHITECTURE.md](https://www.google.com/search?q=../architecture/ARCHITECTURE.md)").
- Reference code with repository-relative links, e.g.
`[ExampleFile.ext](../path/to/ExampleFile.ext)`.

## Diagrams

- Author diagrams with [Mermaid](https://mermaid.js.org/) in fenced ```mermaid``` blocks so they render on GitHub/GitLab/Forgejo/Gitea and stay diffable.
- Use Mermaid for domain relationships, component interactions and data flows, and state machines.
- Avoid binary image exports.

## Architecture Decision Records (ADRs)

- Record significant architectural decisions under `docs/architecture/ADR/`.
- Number ADRs sequentially: `NNNN-short-title.md` (e.g., `0003-biometric-auth-with-device-fallback.md`).
- ADRs are immutable once accepted; supersede rather than rewrite them.
- Add each new ADR to the `docs/architecture/ARCHITECTURE.md` index under the "Architecture decisions" section.

## Markdown quality

Documentation is linted by markdownlint. Before finishing:

- Surround headings, lists, and fenced code blocks with blank lines.
- Use `-` for unordered lists.
- Specify a language on every code fence (e.g., `swift`, `rust`, `text`, `yaml`, `bash`).
- Keep tables well-formed with a header separator row.

If using a task runner for linting, verify with:

```bash
mise run lint:all
```

## Checklist before finishing

- [ ] Page is in the correct Diátaxis section.
- [ ] Parent `README.md` links to the new/changed page.
- [ ] Frontmatter YAML is present and `update_date` is refreshed.
- [ ] Links resolve correctly (especially relative paths to code source files).
- [ ] Diagrams use Mermaid.
- [ ] If a major architectural change was made, a new ADR is created.
