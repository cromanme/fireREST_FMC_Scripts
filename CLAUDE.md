# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Python project providing example scripts for configuring Cisco Firepower Management Center (FMC) via the [fireREST](https://github.com/kaisero/fireREST) library. Currently in early development.

## Setup

```bash
# Activate virtual environment
.venv\Scripts\activate       # Windows
source .venv/bin/activate    # Unix/macOS

# Install project and dependencies
pip install -e .
```

## Commands

```bash
# Run the main script
python main.py

# Add a dependency (e.g., fireREST)
# Edit pyproject.toml dependencies list, then:
pip install -e .
```

## Architecture

- **main.py** — entry point; all example logic lives here or in scripts imported from here
- **pyproject.toml** — project metadata and dependency declarations (PEP 517/518); Python >= 3.14 required
- **.python-version** — pins Python 3.14 for pyenv users

## FMC / fireREST Context

Scripts interact with the FMC REST API. Typical usage requires:
- FMC hostname/IP
- API credentials (username + password, or token)
- SSL verification flag (often disabled in lab environments)

When adding FMC connection code, credentials should be passed via environment variables or a config file — never hardcoded.

### Re-linking objects on another FMC

Object UUIDs differ between FMCs. When a script builds payloads from data exported from another FMC, resolve every object reference with `utils.resolve_object_by_name(fmc, obj_ref, cache)` (one `cache` dict per run) — never write a new per-script lookup. Add any new object type to `utils.OBJECT_TYPE_TO_CLIENT_ATTR`. See the `fmc-cross-fmc-objects` skill in `.claude/skills/` for the full pattern.
