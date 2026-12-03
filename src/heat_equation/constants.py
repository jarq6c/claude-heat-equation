"""Constants shared across the package.

Values live here, in one place, so they can be changed later without
editing the modules that use them.
"""

__all__ = ["PLATE_SIDE_LENGTH", "RELATIVE_TOLERANCE"]

PLATE_SIDE_LENGTH: float = 0.1
"""Length of each side of the square plate, in meters."""

RELATIVE_TOLERANCE: float = 1e-9
"""Relative tolerance for floating-point rounding in input checks.

Used where a ratio of inputs must be a whole number, and for the stability
limit, so that rounding alone does not make an input invalid.
"""
