"""Simulate heat flow through a square plate with the 2D heat equation.

The solver is in ``heat_equation.solver``. Shared constants, such as the plate
size, are in ``heat_equation.constants``.
"""

# The single source of the package version. hatchling reads it at build time;
# see [tool.hatch.version] in pyproject.toml.
__version__: str = "0.1.0"

__all__ = ["__version__"]
