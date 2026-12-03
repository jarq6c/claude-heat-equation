# heat_equation

`heat_equation` simulates heat flow through a solid, uniform, square plate,
0.1 m on each side. The whole left edge is held at one temperature, the other
edges stay at the plate's starting temperature, and the solver computes how
the temperature spreads over time using the 2D heat equation.

## Installation

The development environment is managed with [pixi](https://pixi.sh). After
installing pixi, clone the repository and run:

```bash
pixi install
```

## Usage

```python
from heat_equation.solver import solve_heat_equation

result = solve_heat_equation(
    grid_spacing_x=0.01,  # meters
    grid_spacing_y=0.01,  # meters
    timestep=0.2,  # seconds
    total_time=60.0,  # seconds
    output_interval=10.0,  # seconds between saved frames
    diffusivity=1e-4,  # square meters per second
    left_boundary_temperature=100.0,  # degrees Celsius
    initial_temperature=20.0,  # degrees Celsius
)
result.temperature.shape
# (7, 11, 11): 7 frames of an 11 x 11 grid of nodes
round(float(result.temperature[-1, 5, 5]), 1)
# 40.0
```

By 60 s the plate has settled, and its center sits a quarter of the way from
the other edges' 20 °C to the left edge's 100 °C.

See the [API reference](api.md) for the full interface, including the errors it
raises.

## Development

```bash
pixi run check   # format check, lint, type check, and tests
pixi run docs    # build this site into site/
```
