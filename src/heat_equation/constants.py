"""Physical constants shared across the package.

Values live here, in one place, so they can be changed later without
editing the modules that use them.
"""

__all__ = ["PLATE_SIDE_LENGTH"]

PLATE_SIDE_LENGTH: float = 0.1
"""Length of each side of the square plate, in meters."""
