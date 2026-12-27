#!/usr/bin/env python3
"""Resolve the local Chromium executable for the Meridian acceptance tests.

An explicit MERIDIAN_CHROMIUM path takes precedence. On Linux, an existing
/usr/bin/chromium is preferred for compatibility; elsewhere Playwright uses
its own installed Chromium. No network access or credential loading occurs.
"""
from __future__ import annotations

import os
from pathlib import Path


def chromium_launch_options(**options):
    """Return launch options without changing sandbox or other test settings."""
    executable = os.environ.get("MERIDIAN_CHROMIUM")
    if not executable:
        default = Path("/usr/bin/chromium")
        if default.is_file():
            executable = str(default)
    if executable:
        options["executable_path"] = executable
    return options
