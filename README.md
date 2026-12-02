# claude-heat-equation

[![CI](https://github.com/jarq6c/claude-heat-equation/actions/workflows/ci.yml/badge.svg)](https://github.com/jarq6c/claude-heat-equation/actions/workflows/ci.yml)
[![Docs](https://github.com/jarq6c/claude-heat-equation/actions/workflows/docs.yml/badge.svg)](https://jarq6c.github.io/claude-heat-equation/)

`heat_equation` is a Python package that solves the heat equation. This
description is a placeholder until `SPEC.md` defines the project's
requirements.

The project was created from a template for Python projects developed with
[Claude Code](https://code.claude.com/docs), which sets up a review-gated
workflow: Claude proposes each change, the developer reviews it on GitHub,
and nothing moves forward without approval. For now the package still holds
the template's example, which computes the Nash-Sutcliffe efficiency of
simulated streamflow. Documentation: <https://jarq6c.github.io/claude-heat-equation/>.

## What's included

| Path | Purpose |
|---|---|
| `CLAUDE.md` | How Claude works: the development workflow, review gates, Git branching, pull request contents, and what needs approval. Claude Code loads it in every session. |
| `STYLE.md` | Style, standards, and coding conventions for Python code, tests, tooling, and documentation. |
| `SPEC.md` | The project's requirements, with IDs such as `REQ-001-NSE`, public interfaces, and checkable acceptance criteria. |
| `.claude/settings.json` | Claude Code permission rules and hooks (see below). |
| `pyproject.toml` | Package metadata, the pixi environments and tasks, and tool settings. |
| `pixi.lock` | Exact versions of every package in the development environment. |
| `src/heat_equation/` | The example package. |
| `tests/` | Tests for the example package, mapped to the acceptance criteria in `SPEC.md`. |
| `mkdocs.yml`, `docs/` | The documentation site, built with Zensical. API pages come from docstrings. |
| `.github/workflows/` | `ci.yml` runs the checks and builds the docs on every pull request. `docs.yml` publishes the docs to GitHub Pages from `main`. |
| `.github/rulesets/protect-main.json` | A branch ruleset for `main` that you import once (see [Protecting `main`](#protecting-main)). |
| `.github/CODEOWNERS` | A commented-out template for assigning reviewers to files (see [Going further](#going-further)). |
| `SECURITY.md` | How to report a vulnerability privately. |
| `.flake8`, `.gitattributes`, `.gitignore` | Linter settings, lock file handling, and ignored files, including the local `HANDOFF.md`. |

## Getting started

This template is intended for Linux. The development environment is locked
for `linux-64` only.

Install [pixi](https://pixi.sh), then open a new terminal and check that it
is found:

```bash
pixi --version
```

If the command is not found, see [Troubleshooting](#troubleshooting). Then,
from the repository:

```bash
pixi install
```

```bash
pixi run check
```

`pixi run check` runs the format check, lint, type check, and tests. Other tasks:

| Task | Runs |
|---|---|
| `pixi run format` | isort, then black, on `src` and `tests` |
| `pixi run docs` | Builds the documentation site into `site/`, failing on warnings |
| `pixi run build` | Builds the package and checks it with `twine` |

## How the workflow works

1. **Specify.** Write the requirements in `SPEC.md`. Claude never invents
   requirements; work the spec doesn't cover needs your explicit instructions.
2. **Design.** Claude proposes each change as a GitHub issue or draft pull
   request, then stops for your approval.
3. **Implement.** Claude makes only the approved change, on a new branch named
   `claude/<short-description>`.
4. **Review.** Claude opens one small pull request at a time, lists the
   decisions you need to review, and reports every check as passed, failed,
   skipped, not available, or not run. You resolve review threads; Claude
   replies with the commit that addressed each one.

Between sessions, Claude keeps notes in `HANDOFF.md`, a local file that is
never committed. It records the current state, the next action, blockers, and
open questions. A new session in Claude Code on the web starts from a fresh
copy of the repository, so it does not have the notes from earlier sessions
(resuming the same session keeps them). There, the issues and pull requests
are the lasting record: start by naming the open issue or pull request.

## Claude Code settings

**Permissions.** By default, Claude asks before every shell command and every
file edit. Reading and searching files does not prompt. `.claude/settings.json`
pre-approves nothing. Its only rules are a short `deny` list that blocks force
pushes, `git reset --hard`, recursive deletes, `pip`, `uv`, and reading `.env`
files. The deny rules match command text, so they are a backstop, not a
guarantee: the prompt is the main protection.

**Changing the defaults for yourself.** To stop prompts for commands you
trust, add your own rules to `.claude/settings.local.json`. This file is
ignored by Git, so your choices stay on your machine. Choosing **Yes, don't
ask again** at a prompt saves a rule there for you, or you can create the file
yourself:

```json
{
  "permissions": {
    "allow": [
      "Bash(git status)",
      "Bash(git diff *)",
      "Bash(pixi run check)"
    ]
  }
}
```

Allow exact commands rather than broad patterns: `Bash(pixi run *)`, for
example, would approve any command that pixi can run. Your local rules add to
the project's rules, and the project's `deny` rules still apply.

**Secret files.** Only `.env` and `.env.*` at the repository root are blocked
from reading. If your project keeps other secrets, such as `.env` files in
subfolders, private keys, or `~/.pypirc`, add matching `Read` rules to `deny`,
for example `"Read(./**/.env)"` or `"Read(./**/*.pem)"`.

**Hooks.**
- At the start of each session, the contents of `HANDOFF.md` are loaded into
  Claude's context, after a line giving the time the file was last modified.
  Claude reports that time to you and compares it with the file's own
  `Last updated` line. A later change you did not make is a warning sign: see
  [Dependencies and prompt injection](#going-further).
- After each file Claude edits or writes, `pixi run format` runs, so code
  always matches `STYLE.md` and pull requests never contain formatting-only
  changes.

## Using this template

1. Click **Use this template** on GitHub to create a new repository, then
   clone it.
2. Set up the environment and run the checks, as described in
   [Getting started](#getting-started).
3. To publish documentation, set **Settings → Pages → Source** to
   **GitHub Actions**.
4. Protect `main` by importing the ruleset, as described in
   [Protecting `main`](#protecting-main).
5. Under **Settings → Advanced Security** (called **Code security** on some
   accounts), turn on **Dependabot alerts**, **Dependabot security updates**,
   and **Private vulnerability reporting**. `SECURITY.md` points reporters to
   the last one.
6. Rename the example package for your project. You can ask Claude to do
   this in your first session (see [Your first session](#your-first-session)),
   or do it yourself:
   1. Rename the package folder, using your package's name in place of
      `your_package`:

      ```bash
      git mv src/heat_equation src/your_package
      ```

   2. Replace every remaining mention, including those in `pyproject.toml`,
      the tests, `docs/`, `mkdocs.yml`, and `SPEC.md`. This lists them:

      ```bash
      git grep -n heat_equation -- ':!pixi.lock'
      ```

   3. Replace the links to this template's repository, such as the badges
      and URLs in `README.md`, `mkdocs.yml`, and `[project.urls]` in
      `pyproject.toml`. This lists them:

      ```bash
      git grep -n jarq6c
      ```

      Also set `authors` in `pyproject.toml`.
   4. Update `pixi.lock` for the new name, then run the checks. Commit
      `pixi.lock` with the rename. Skipping this step makes CI fail, because
      CI only installs from an up-to-date lock file.

      ```bash
      pixi install
      ```

      ```bash
      pixi run check
      ```

   5. Rewrite the top of this README to describe your project. Keep the
      sections you still find useful.
7. Replace the example requirements in `SPEC.md` with your project's, and set
   its `Status` line as appropriate to `alpha`, `beta`, `candidate`, or
   `release`.
8. Adjust `STYLE.md` if your project uses different conventions.

## Your first session

**Connect Claude to GitHub.** Claude proposes work as GitHub issues and pull
requests, so it needs access to your repository:

- In Claude Code on your computer, install the
  [GitHub CLI](https://cli.github.com) and sign in:

  ```bash
  gh auth login
  ```

- In Claude Code on the web, connect GitHub in the Claude app when you start
  a session.

**What to expect.**

- Claude asks before every shell command and every file edit. Read each
  command before approving it. See [Claude Code settings](#claude-code-settings)
  for how to stop prompts for commands you trust.
- If `HANDOFF.md` exists, Claude tells you when it was last modified. There is
  none in a new repository.
- Claude does not start work right away. It first proposes the change as a
  GitHub issue and stops. Comment on the issue to approve it or ask for
  changes, then tell Claude. After the work, it opens a pull request and stops
  again for your review.

**A first prompt.** Renaming the example package is a good first task: every
new project needs it, and it walks through the whole workflow, from issue to
merged pull request. For example:

> Rename `heat_equation` to `flow_metrics`, following the rename steps in
> README.md.

After that, start on your own project:

> Help me write the first requirement in SPEC.md. The package should …

## Troubleshooting

| Problem | Fix |
|---|---|
| `pixi: command not found` after installing pixi | Open a new terminal. If it is still not found, add `~/.pixi/bin` to `PATH` in your shell profile, such as `~/.bashrc`. |
| CI fails with `lock file not up-to-date with the workspace` | `pyproject.toml` changed without updating `pixi.lock`, often after a rename. Run `pixi install`, commit `pixi.lock`, and push. |
| The documentation site returns 404 | Set **Settings → Pages → Source** to **GitHub Actions**, then wait for the Docs workflow on `main` to finish. |
| A hook error or timeout after Claude's first edit | The format hook may be installing the environment, which can take longer than the hook's 60-second limit. Run `pixi install` before starting Claude. |
| Claude cannot open issues or pull requests | Connect Claude to GitHub (see [Your first session](#your-first-session)). |
| `HANDOFF.md` is missing in a Claude Code on the web session | Each new session starts from a fresh copy of the repository. Tell Claude which issue or pull request to pick up. |

## Protecting `main`

Repositories created from a template do not copy its branch rules, so set
them up once in each new repository:

1. Open **Settings → Rules → Rulesets**.
2. Choose **New ruleset → Import a ruleset**, and select
   `.github/rulesets/protect-main.json` from your copy of this repository.
3. Review the rules and choose **Create**.

The ruleset applies to the default branch. It:

- requires every change to arrive through a pull request;
- requires the `check` job in `ci.yml` to pass before merging;
- requires 0 approvals, so a solo developer can merge their own pull
  requests without bypassing the rules;
- blocks deleting the branch and force pushing to it.

The `check` status appears after CI has run once. If the import cannot find
it, run CI on a pull request first, then add it under **Require status
checks to pass**.

**Working with a team.** Raise **Required approvals** to 1 or more, so every
change gets a second reader. Then consider **Dismiss stale pull request
approvals when new commits are pushed**, so an approval covers the final
code, and **Require review from Code Owners** (see below).

## Going further

The template leaves these practices off by default, because each adds setup
or extra pull requests. Consider them as your project grows.

**Assign code owners.** `.github/CODEOWNERS` lists who reviews which files.
Every line ships commented out. Uncomment the lines you want and replace
`@your-username` with your GitHub username or team. GitHub then requests a
review from the owners whenever a pull request changes their files. The most
useful entries cover the files that control what runs automatically:
`.claude/`, `.github/`, `pyproject.toml`, and `pixi.lock`. To make that
review required, turn on **Require review from Code Owners** in the ruleset.
Leave it off if you work alone: you cannot approve your own pull requests, so
it would block every merge.

**Pin GitHub Actions to commit SHAs.** The workflows refer to actions by
version tag, such as `actions/checkout@v7.0.1`. A tag can be moved to
different code after you start using it; a full commit SHA cannot. To pin,
replace each tag with its commit SHA and keep the tag in a comment, for
example `actions/checkout@<sha> # v7.0.1`. Then add a
`.github/dependabot.yml` that updates the `github-actions` ecosystem, so
Dependabot opens pull requests when new versions come out:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
    groups:
      actions:
        patterns: ["*"]
```

**Keep dependencies current.** `pixi.lock` keeps every package at the
version it was locked at, including any with known security problems. About
once a month, update it in its own pull request:

```bash
pixi update
```

```bash
pixi run check
```

Review the changes to `pixi.lock` in the pull request, and merge once CI
passes.

**Dependencies and prompt injection.** Code in a Python package runs when
the package is installed or imported, and `pixi run check` imports your
dependencies on every run. A compromised package, or one you add to try out,
can do two things that affect Claude. It can print text that tries to steer
Claude, which reaches Claude as command output. Or it can quietly edit files
that Git ignores and that Claude trusts, such as `HANDOFF.md`,
`.claude/settings.local.json`, or `~/.claude/settings.json`. Changes to
those files never appear in a pull request. To lower the risk:

- Try new packages away from your project: in a scratch pixi project in
  another folder, a cloud session, or a container.
- Prefer packages from conda-forge over `pypi-dependencies`. Installing a
  PyPI package from source runs its build code.
- When a pull request adds or updates a dependency, read the `pixi.lock`
  changes, not just `pyproject.toml`.
- Now and then, list the ignored files with `git status --ignored`, and read
  `.claude/settings.local.json` and `~/.claude/settings.json` for rules or
  hooks you did not add.
- Stay in the default permission mode, where Claude asks first, while you
  work on dependencies. Before approving, read any command that touches
  `.claude/`, `CLAUDE.md`, `HANDOFF.md`, the network, or `git push`.

**Check secret scanning.** Under **Settings → Advanced Security**, make sure
**Secret scanning** and **Push protection** are on. Push protection rejects
a push that contains a known kind of secret, such as an API key, before it
reaches GitHub.

## License

Apache License 2.0. See `LICENSE`.
