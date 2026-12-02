# SPEC.md

**Status:** alpha

<!--
How to maintain this file

SPEC.md defines what this project builds. STYLE.md defines how code is
written, and CLAUDE.md defines how Claude Code works. Keep those topics out
of this file.

1. Change the Status line above as the spec matures:
   - alpha (default): requirements are being drafted and may change freely.
   - beta: all planned requirements are written; they may still change
     after review.
   - candidate: requirements are frozen pending final review; only
     corrections.
   - release: requirements are agreed; changes go through a reviewed PR.
   The status describes how settled the spec is. Implementation may start
   at any status once its design is approved.
2. Give each requirement an ID of the form REQ-###-TAG: the next unused
   three-digit number, then a short uppercase tag naming the subject, such
   as REQ-001-NSE. Tags use letters, digits, and hyphens. Once assigned,
   the full ID never changes, and the number is never reused. Always cite
   the full ID, not just the number. To drop a requirement, add
   "(withdrawn)" to its heading and say why, so references in PRs and
   commits stay valid.
   Track progress on requirements in HANDOFF.md, not in this file.
3. When a requirement adds or changes a public function or class, record its
   interface: module, signature, inputs with units, return value, and errors.
4. Write acceptance criteria that a test or a reviewer can check: a specific
   input, action, or condition and the expected result.
5. Move each open question into a requirement, constraint, or non-goal once
   it is answered.
-->

## Purpose

`heat_equation` simulates heat flow through a solid, uniform, square plate
whose left edge is held at a fixed temperature. A numerical solver computes
the plate's temperature over time, and an interactive web interface lets the
user set the parameters, boundary condition, and initial condition, run the
simulation, and watch an animation of the result. Its audience is students
and educators exploring the heat equation.

## Scope

### In scope

- Solving the 2D heat equation on a square plate of fixed size, with the
  left edge at a user-chosen temperature and the other edges at the initial
  temperature.
- Validating inputs and reporting invalid ones with clear errors, including
  timesteps that would make the numerical scheme unstable.
- A Panel interface that sets the parameters and runs the simulation, and a
  Plotly animation of the results. These will be specified in later
  requirements.

### Non-goals

- Other plate shapes or sizes, non-uniform materials, or 3D geometry.
- Other boundary conditions, such as insulated edges, heat flux, or
  temperatures that change over time.
- Running the simulation in real time.
- Reading or writing data files.

## Requirements

Each requirement has an ID, a short title, a description, an interface when it
adds public code, and acceptance criteria.

### REQ-001-NSE: Compute the Nash-Sutcliffe efficiency (withdrawn)

Withdrawn: this was the template's example requirement and does not apply
to this project. The example code in `heat_equation.metrics` will be removed
in a later change.

### REQ-002-SOLVER: Solve the 2D heat equation on a square plate

- **Description:** Provide a function that computes the temperature of a
  solid, uniform, square plate over time by solving the 2D heat equation,
  dT/dt = alpha * (d2T/dx2 + d2T/dy2), where T is temperature, t is time,
  and alpha is the material's thermal diffusivity. The plate is 0.1 m on
  each side. The entire left edge, including its two corners, is held at
  the left boundary temperature from time 0. The rest of the top, bottom,
  and right edges is held at the initial temperature. The interior starts
  at the initial temperature. The solver uses the explicit forward-time,
  centered-space (FTCS) finite-difference scheme, vectorized with NumPy.
- **Interface:**
  - Module: `heat_equation.solver`
  - Signature:
    `solve_heat_equation(*, grid_spacing_x: float, grid_spacing_y: float,
    timestep: float, total_time: float, output_interval: float,
    diffusivity: float, left_boundary_temperature: float,
    initial_temperature: float) -> SimulationResult`
  - Inputs: `grid_spacing_x` and `grid_spacing_y` in meters; `timestep`,
    `total_time`, and `output_interval` (the simulated time between saved
    frames) in seconds; `diffusivity` in square meters per second;
    `left_boundary_temperature` and `initial_temperature` in degrees
    Celsius.
  - Returns: `SimulationResult`, a frozen dataclass with these fields:
    - `times`: simulated time of each saved frame, in seconds, with shape
      `(frames,)`.
    - `x` and `y`: node positions in meters, from 0 to 0.1 inclusive.
    - `temperature`: temperature at each node in degrees Celsius, with
      shape `(frames, len(y), len(x))`.
  - Raises `ValueError` if:
    - any input is not finite;
    - a grid spacing, the timestep, the total time, the output interval,
      or the diffusivity is not positive;
    - a grid spacing does not divide 0.1 m into a whole number of cells;
    - the output interval is not a whole multiple of the timestep, or the
      total time is not a whole multiple of the output interval;
    - the timestep is above the stability limit, that is, when
      `diffusivity * timestep * (1 / grid_spacing_x**2 + 1 /
      grid_spacing_y**2) > 1/2`. The message states the largest stable
      timestep.
    "Whole" allows for floating-point rounding.
- **Acceptance criteria:**
  - `times` runs from 0 to `total_time` in steps of `output_interval`.
  - The first frame is the initial condition: the left edge at the left
    boundary temperature and every other node at the initial temperature.
  - Every edge node keeps its boundary temperature in every frame.
  - When the left boundary and initial temperatures are equal, every node
    of every frame equals that temperature.
  - Every temperature lies between the initial and left boundary
    temperatures.
  - With 21 nodes on each side, after a run long enough to reach steady
    state (`total_time` of at least 3 * 0.1**2 / `diffusivity`):
    - the plate center is at `initial_temperature + (left_boundary_temperature
      - initial_temperature) / 4`, to within 1e-6 of the temperature
      difference;
    - every interior node matches the analytic steady-state solution
      (a Fourier series) to within 1% of the temperature difference.
  - Each invalid input listed under Raises produces `ValueError`.

## Constraints

- Python 3.13 or newer.
- The solver depends only on NumPy. The interface and visualization will
  add Panel and Plotly as runtime dependencies.
- Development environments are supported on `linux-64` only, for now.
- Licensed under the Apache License 2.0.

## Open design questions

- The interface (Panel) and visualization (Plotly) requirements, including
  the material presets for diffusivity and the playback speed of the
  animation.
- Whether to set a measurable speed target for the solver, such as a grid
  size, step count, and time limit.
