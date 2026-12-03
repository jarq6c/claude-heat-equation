"""Numerical solver for heat flow through a square plate.

Implements ``REQ-002-SOLVER`` in ``SPEC.md``.
"""

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from heat_equation.constants import PLATE_SIDE_LENGTH

__all__ = ["SimulationResult", "solve_heat_equation"]

# Relative tolerance for checks that a ratio of inputs is a whole number, and
# for the stability limit, so that floating-point rounding is not an error.
_RELATIVE_TOLERANCE: float = 1e-9


@dataclass(frozen=True)
class SimulationResult:
    """Temperatures of the plate at each saved time.

    Every array is read-only.

    Attributes
    ----------
    times : numpy.ndarray
        Simulated time of each saved frame, in seconds, with shape
        ``(frames,)``.
    x : numpy.ndarray
        Node positions along the plate's width, in meters, from 0 to the
        plate side length inclusive.
    y : numpy.ndarray
        Node positions along the plate's height, in meters, from 0 to the
        plate side length inclusive.
    temperature : numpy.ndarray
        Temperature at each node, in degrees Celsius, with shape
        ``(frames, len(y), len(x))``.
    """

    times: NDArray[np.float64]
    x: NDArray[np.float64]
    y: NDArray[np.float64]
    temperature: NDArray[np.float64]


def solve_heat_equation(
    *,
    grid_spacing_x: float,
    grid_spacing_y: float,
    timestep: float,
    total_time: float,
    output_interval: float,
    diffusivity: float,
    left_boundary_temperature: float,
    initial_temperature: float,
) -> SimulationResult:
    """Simulate heat flow through a square plate heated or cooled on one side.

    The plate is uniform and square, with sides of ``PLATE_SIDE_LENGTH``. The
    whole left edge, corners included, is held at
    ``left_boundary_temperature`` from time 0. The rest of the edges are held
    at ``initial_temperature``, which is also the starting temperature of the
    interior.

    Parameters
    ----------
    grid_spacing_x : float
        Distance between nodes along the plate's width, in meters.
    grid_spacing_y : float
        Distance between nodes along the plate's height, in meters.
    timestep : float
        Simulated time per step of the scheme, in seconds.
    total_time : float
        Simulated time to run, in seconds.
    output_interval : float
        Simulated time between saved frames, in seconds.
    diffusivity : float
        Thermal diffusivity of the plate's material, in square meters per
        second.
    left_boundary_temperature : float
        Temperature of the left edge, in degrees Celsius.
    initial_temperature : float
        Starting temperature of the plate, and the temperature of its top,
        bottom, and right edges, in degrees Celsius.

    Returns
    -------
    SimulationResult
        Frames from time 0 to ``total_time``, one every ``output_interval``.

    Raises
    ------
    ValueError
        If any input is not finite; if a grid spacing, the timestep, the
        total time, the output interval, or the diffusivity is not positive;
        if a grid spacing does not divide the plate side into a whole number
        of cells; if the output interval is not a whole multiple of the
        timestep, or the total time is not a whole multiple of the output
        interval; or if the timestep is above the stability limit.

    Notes
    -----
    The scheme solves the 2D heat equation,
    ``dT/dt = diffusivity * (d2T/dx2 + d2T/dy2)``, with the explicit
    forward-time, centered-space (FTCS) finite-difference method [1]_. It is
    stable when
    ``diffusivity * timestep * (1 / grid_spacing_x**2 + 1 / grid_spacing_y**2)
    <= 1/2``. Within that limit, every temperature stays between the initial
    and left boundary temperatures.

    References
    ----------
    .. [1] LeVeque, R. J. (2007). *Finite difference methods for ordinary and
       partial differential equations: Steady-state and time-dependent
       problems*. Society for Industrial and Applied Mathematics.
       https://doi.org/10.1137/1.9780898717839
    """
    inputs = {
        "grid_spacing_x": grid_spacing_x,
        "grid_spacing_y": grid_spacing_y,
        "timestep": timestep,
        "total_time": total_time,
        "output_interval": output_interval,
        "diffusivity": diffusivity,
        "left_boundary_temperature": left_boundary_temperature,
        "initial_temperature": initial_temperature,
    }
    for name, value in inputs.items():
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value}.")
    for name in (
        "grid_spacing_x",
        "grid_spacing_y",
        "timestep",
        "total_time",
        "output_interval",
        "diffusivity",
    ):
        if inputs[name] <= 0:
            raise ValueError(f"{name} must be positive, got {inputs[name]}.")

    cells_x = _whole_ratio(
        PLATE_SIDE_LENGTH,
        grid_spacing_x,
        f"grid_spacing_x must divide the plate side of {PLATE_SIDE_LENGTH} m "
        "into a whole number of cells",
    )
    cells_y = _whole_ratio(
        PLATE_SIDE_LENGTH,
        grid_spacing_y,
        f"grid_spacing_y must divide the plate side of {PLATE_SIDE_LENGTH} m "
        "into a whole number of cells",
    )
    steps_per_frame = _whole_ratio(
        output_interval,
        timestep,
        "output_interval must be a whole multiple of timestep",
    )
    saved_intervals = _whole_ratio(
        total_time,
        output_interval,
        "total_time must be a whole multiple of output_interval",
    )

    inverse_spacing_sum = 1 / grid_spacing_x**2 + 1 / grid_spacing_y**2
    largest_stable_timestep = 1 / (2 * diffusivity * inverse_spacing_sum)
    if timestep > largest_stable_timestep * (1 + _RELATIVE_TOLERANCE):
        raise ValueError(
            f"timestep of {timestep} s is above the stability limit; the "
            f"largest stable timestep is {largest_stable_timestep} s."
        )

    temperature = _advance(
        cells_x=cells_x,
        cells_y=cells_y,
        steps_per_frame=steps_per_frame,
        frame_count=saved_intervals + 1,
        coefficient_x=diffusivity * timestep / grid_spacing_x**2,
        coefficient_y=diffusivity * timestep / grid_spacing_y**2,
        left_boundary_temperature=left_boundary_temperature,
        initial_temperature=initial_temperature,
    )
    times = np.linspace(0.0, total_time, saved_intervals + 1)
    x = np.linspace(0.0, PLATE_SIDE_LENGTH, cells_x + 1)
    y = np.linspace(0.0, PLATE_SIDE_LENGTH, cells_y + 1)
    for array in (times, x, y, temperature):
        array.flags.writeable = False
    return SimulationResult(times=times, x=x, y=y, temperature=temperature)


def _whole_ratio(numerator: float, denominator: float, message: str) -> int:
    """Return ``numerator / denominator`` as a positive whole number.

    Parameters
    ----------
    numerator : float
        Positive dividend.
    denominator : float
        Positive divisor, in the same unit as ``numerator``.
    message : str
        Start of the error message, naming the argument and the rule.

    Returns
    -------
    int
        The ratio, rounded to the nearest whole number.

    Raises
    ------
    ValueError
        If the ratio is less than 1 or is not within the relative tolerance
        of a whole number.
    """
    ratio = numerator / denominator
    count = round(ratio)
    if count < 1 or abs(ratio - count) > _RELATIVE_TOLERANCE * ratio:
        raise ValueError(f"{message}; the ratio is {ratio}.")
    return count


def _advance(
    *,
    cells_x: int,
    cells_y: int,
    steps_per_frame: int,
    frame_count: int,
    coefficient_x: float,
    coefficient_y: float,
    left_boundary_temperature: float,
    initial_temperature: float,
) -> NDArray[np.float64]:
    """Run the FTCS scheme and return the saved frames.

    Parameters
    ----------
    cells_x : int
        Number of cells along the plate's width.
    cells_y : int
        Number of cells along the plate's height.
    steps_per_frame : int
        Number of timesteps between saved frames.
    frame_count : int
        Number of frames to save, including the initial condition.
    coefficient_x : float
        Dimensionless ``diffusivity * timestep / grid_spacing_x**2``.
    coefficient_y : float
        Dimensionless ``diffusivity * timestep / grid_spacing_y**2``.
    left_boundary_temperature : float
        Temperature of the left edge, in degrees Celsius.
    initial_temperature : float
        Starting temperature and the temperature of the other edges, in
        degrees Celsius.

    Returns
    -------
    numpy.ndarray
        Temperatures in degrees Celsius, with shape
        ``(frame_count, cells_y + 1, cells_x + 1)``.
    """
    current = np.full((cells_y + 1, cells_x + 1), initial_temperature)
    current[:, 0] = left_boundary_temperature
    frames = np.empty((frame_count, cells_y + 1, cells_x + 1))
    frames[0] = current
    for frame_index in range(1, frame_count):
        for _step_index in range(steps_per_frame):
            interior = current[1:-1, 1:-1]
            current[1:-1, 1:-1] = (
                interior
                + coefficient_x
                * (current[1:-1, 2:] - 2 * interior + current[1:-1, :-2])
                + coefficient_y
                * (current[2:, 1:-1] - 2 * interior + current[:-2, 1:-1])
            )
        frames[frame_index] = current
    return frames
