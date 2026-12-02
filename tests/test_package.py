"""Smoke tests for the installed package."""

from importlib.metadata import version

import heat_equation


def test_version_is_a_nonempty_string() -> None:
    assert isinstance(heat_equation.__version__, str)
    assert heat_equation.__version__ != ""


def test_installed_metadata_matches_version_attribute() -> None:
    # hatchling reads __version__ at build time, so the installed metadata
    # must report the same version.
    installed_version = version(heat_equation.__name__)
    assert installed_version == heat_equation.__version__
