"""Tests for heat_equation.solver, covering REQ-002-SOLVER in SPEC.md."""

import math

import numpy as np
import pytest
from numpy.typing import NDArray

from heat_equation.constants import PLATE_SIDE_LENGTH
from heat_equation.solver import SimulationResult, solve_heat_equation

# With a diffusivity of 1e-4 m^2/s and 0.01 m spacing in both directions, the
# stability limit is 1 / (2 * 1e-4 * (1 / 0.01**2 + 1 / 0.01**2)) = 0.25 s.
VALID_INPUTS: dict[str, float] = {
    "grid_spacing_x": 0.01,
    "grid_spacing_y": 0.01,
    "timestep": 0.2,
    "total_time": 10.0,
    "output_interval": 1.0,
    "diffusivity": 1e-4,
    "left_boundary_temperature": 100.0,
    "initial_temperature": 20.0,
}


def solve(**overrides: float) -> SimulationResult:
    """Run the solver on ``VALID_INPUTS`` with some inputs replaced."""
    return solve_heat_equation(**(VALID_INPUTS | overrides))


def steady_state_fraction(
    x: NDArray[np.float64], y: NDArray[np.float64]
) -> NDArray[np.float64]:
    """Return the analytic steady state as a fraction of the temperature rise.

    The fraction is 1 on the left edge and 0 on the other edges. The series
    is sum over odd n of 4 / (n pi) * sinh(n pi (L - x) / L) / sinh(n pi)
    * sin(n pi y / L). The sinh ratio is rewritten with exponentials so that
    large n does not overflow.
    """
    x_grid, y_grid = np.meshgrid(x, y)
    fraction = np.zeros_like(x_grid)
    for term_number in range(1, 2001, 2):
        wavenumber = term_number * math.pi / PLATE_SIDE_LENGTH
        sinh_ratio = (
            np.exp(-wavenumber * x_grid)
            * (1 - np.exp(-2 * wavenumber * (PLATE_SIDE_LENGTH - x_grid)))
            / (1 - math.exp(-2 * wavenumber * PLATE_SIDE_LENGTH))
        )
        fraction += (
            4
            / (term_number * math.pi)
            * sinh_ratio
            * np.sin(wavenumber * y_grid)
        )
    return fraction


# ---------------------------------------------------------------------------
# Output layout
# ---------------------------------------------------------------------------


def test_times_run_from_zero_to_total_time() -> None:
    result = solve()
    # 10 s of output every 1 s gives 11 frames: 0, 1, ..., 10.
    np.testing.assert_allclose(result.times, np.arange(11.0))


def test_shapes_follow_the_grid() -> None:
    result = solve(grid_spacing_x=0.01, grid_spacing_y=0.02)
    # 0.1 m / 0.01 m = 10 cells, 11 nodes; 0.1 m / 0.02 m = 5 cells, 6 nodes.
    assert result.x.shape == (11,)
    assert result.y.shape == (6,)
    assert result.temperature.shape == (11, 6, 11)
    assert result.x[0] == 0.0
    assert result.x[-1] == pytest.approx(PLATE_SIDE_LENGTH)
    assert result.y[-1] == pytest.approx(PLATE_SIDE_LENGTH)


def test_result_arrays_are_read_only() -> None:
    result = solve()
    for array in (result.times, result.x, result.y, result.temperature):
        with pytest.raises(ValueError, match="read-only"):
            array[0] = 0.0


# ---------------------------------------------------------------------------
# Initial and boundary conditions
# ---------------------------------------------------------------------------


def test_first_frame_is_the_initial_condition() -> None:
    first_frame = solve().temperature[0]
    np.testing.assert_array_equal(first_frame[:, 0], 100.0)
    np.testing.assert_array_equal(first_frame[:, 1:], 20.0)


def test_edges_keep_their_temperatures() -> None:
    temperature = solve().temperature
    np.testing.assert_array_equal(temperature[:, :, 0], 100.0)
    np.testing.assert_array_equal(temperature[:, 0, 1:], 20.0)
    np.testing.assert_array_equal(temperature[:, -1, 1:], 20.0)
    np.testing.assert_array_equal(temperature[:, :, -1], 20.0)


def test_equal_temperatures_stay_uniform() -> None:
    result = solve(left_boundary_temperature=35.0, initial_temperature=35.0)
    np.testing.assert_array_equal(result.temperature, 35.0)


@pytest.mark.parametrize(
    ("left_boundary_temperature", "initial_temperature"),
    [
        pytest.param(100.0, 20.0, id="heating"),
        pytest.param(-10.0, 20.0, id="cooling"),
    ],
)
def test_temperatures_stay_between_boundary_and_initial(
    left_boundary_temperature: float, initial_temperature: float
) -> None:
    # The timestep is at the stability limit, where overshoot is most likely.
    result = solve(
        timestep=0.25,
        left_boundary_temperature=left_boundary_temperature,
        initial_temperature=initial_temperature,
    )
    lower = min(left_boundary_temperature, initial_temperature)
    upper = max(left_boundary_temperature, initial_temperature)
    assert result.temperature.min() >= lower
    assert result.temperature.max() <= upper


# ---------------------------------------------------------------------------
# Steady state
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def steady_state_result() -> SimulationResult:
    # 0.1 m / 0.005 m = 20 cells, 21 nodes per side. The stability limit is
    # 1 / (2 * 1e-4 * 2 / 0.005**2) = 0.0625 s, so 0.05 s is stable. A run of
    # 3 * 0.1**2 / 1e-4 = 300 s reaches steady state.
    return solve(
        grid_spacing_x=0.005,
        grid_spacing_y=0.005,
        timestep=0.05,
        total_time=300.0,
        output_interval=300.0,
    )


def test_steady_state_center_is_a_quarter_of_the_rise(
    steady_state_result: SimulationResult,
) -> None:
    # By symmetry, the four one-hot-edge problems sum to 1 everywhere, so the
    # center of each is 1/4: 20 + (100 - 20) / 4 = 40.
    center = steady_state_result.temperature[-1, 10, 10]
    assert center == pytest.approx(40.0, abs=1e-6 * 80.0)


def test_steady_state_matches_analytic_solution(
    steady_state_result: SimulationResult,
) -> None:
    final_frame = steady_state_result.temperature[-1]
    expected = 20.0 + 80.0 * steady_state_fraction(
        steady_state_result.x, steady_state_result.y
    )
    interior_error = np.abs(final_frame - expected)[1:-1, 1:-1]
    assert interior_error.max() <= 0.01 * 80.0


# ---------------------------------------------------------------------------
# Accepted edge cases
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "overrides",
    [
        # Exactly at the stability limit of 0.25 s; 1.0 / 0.25 = 4 steps.
        pytest.param({"timestep": 0.25}, id="timestep-at-limit"),
        # 0.1 / (0.1 / 3) is 3.0000000000000004 in floating point.
        pytest.param(
            {"grid_spacing_x": 0.1 / 3, "grid_spacing_y": 0.1 / 3},
            id="spacing-rounding",
        ),
        # 0.3 / 0.1 is 2.9999999999999996 in floating point.
        pytest.param(
            {"timestep": 0.1, "output_interval": 0.3, "total_time": 0.9},
            id="interval-rounding",
        ),
    ],
)
def test_accepts_values_within_rounding(overrides: dict[str, float]) -> None:
    result = solve(**overrides)
    assert np.isfinite(result.temperature).all()


# ---------------------------------------------------------------------------
# Invalid inputs
# ---------------------------------------------------------------------------

NON_FINITE_CASES = [
    pytest.param({name: value}, f"{name} must be finite", id=f"{name}-{value}")
    for name in VALID_INPUTS
    for value in (math.nan, math.inf)
]

NON_POSITIVE_CASES = [
    pytest.param(
        {name: value}, f"{name} must be positive", id=f"{name}-{value}"
    )
    for name in (
        "grid_spacing_x",
        "grid_spacing_y",
        "timestep",
        "total_time",
        "output_interval",
        "diffusivity",
    )
    for value in (0.0, -1.0)
]

RULE_CASES = [
    # 0.1 / 0.03 = 3.33 cells.
    pytest.param(
        {"grid_spacing_x": 0.03},
        "grid_spacing_x must divide the plate side",
        id="spacing-x-not-whole",
    ),
    pytest.param(
        {"grid_spacing_y": 0.03},
        "grid_spacing_y must divide the plate side",
        id="spacing-y-not-whole",
    ),
    # 0.1 / 0.3 rounds to 0 cells.
    pytest.param(
        {"grid_spacing_x": 0.3},
        "grid_spacing_x must divide the plate side",
        id="spacing-larger-than-plate",
    ),
    # 0.3 / 0.2 = 1.5 steps per frame.
    pytest.param(
        {"output_interval": 0.3},
        "output_interval must be a whole multiple of timestep",
        id="interval-not-multiple",
    ),
    # 10.5 / 1.0 = 10.5 frames.
    pytest.param(
        {"total_time": 10.5},
        "total_time must be a whole multiple of output_interval",
        id="total-not-multiple",
    ),
    # The limit is 0.25 s (see VALID_INPUTS); 1.0 / 0.5 = 2 steps per frame.
    # Rounding can print the limit as 0.25 or 0.2499...
    pytest.param(
        {"timestep": 0.5},
        r"largest stable timestep is 0\.2(5|49)",
        id="unstable-timestep",
    ),
]


@pytest.mark.parametrize(
    ("overrides", "message"),
    NON_FINITE_CASES + NON_POSITIVE_CASES + RULE_CASES,
)
def test_rejects_invalid_inputs(
    overrides: dict[str, float], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        solve(**overrides)
