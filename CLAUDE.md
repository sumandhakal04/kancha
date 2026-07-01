# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

kancha is a personal AI agent, built in Python, that runs continuously on the user's EC2 instance and is operated entirely through Telegram. Design and implementation details live in `docs/superpowers/specs/` and `docs/superpowers/plans/` on disk — these directories are intentionally git-ignored (local reference only, not pushed to the repo), so consult them directly in the working copy rather than expecting them in git history or on the remote.

No application code has been written yet. The current commit only contains repo scaffolding; the intended architecture (single long-lived process, Telegram interface, scheduler, core agent, independent capability modules, SQLite storage) is documented in the specs/plans above and should be implemented following the task breakdown there.

## Git Workflow

This repo uses **gitflow** (`git-flow` AVH edition, installed via `git flow`):

- `main` — production releases
- `develop` — integration branch; base for new work
- `feature/*` — new work, branch from `develop`: `git flow feature start <name>`, finish with `git flow feature finish <name>`
- `release/*` — release prep, branch from `develop`
- `hotfix/*` — urgent fixes, branch from `main`
- No version tag prefix configured

Do not commit directly to `main`.
