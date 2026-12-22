"""Orbits around a Schwarzschild black hole, in units where G = c = 1."""

from dataclasses import dataclass
from math import sqrt

ISCO_FACTOR = 6.0  # innermost stable circular orbit, in units of mass


@dataclass(frozen=True)
class BlackHole:
    name: str
    mass: float = 1.0

    @property
    def horizon(self) -> float:
        return 2.0 * self.mass

    def orbital_speed(self, radius: float) -> float:
        """Speed of a circular orbit, as measured by a static observer."""
        if radius < ISCO_FACTOR * self.mass:
            raise ValueError(f"no stable orbit at r = {radius:.1f}")
        return sqrt(self.mass / (radius - self.horizon))


if __name__ == "__main__":
    hole = BlackHole("Cygnus X-1")
    for r in (6, 10, 20, 50):
        print(f"{hole.name}\tr = {r:>2}\tv = {hole.orbital_speed(r):.3f} c")
