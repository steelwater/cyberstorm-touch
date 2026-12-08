"""Energy accounting for an action whose legality has already been checked."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MovementEnergy:
    reactor: int
    battery: int

    def __post_init__(self):
        if self.reactor < 0 or self.battery < 0:
            raise ValueError('energy reserves cannot be negative')

    def spend(self, cost: int) -> 'MovementEnergy | None':
        """Return updated reserves, or None if the combined reserves are too low."""
        if cost < 0:
            raise ValueError('energy cost cannot be negative')
        if cost > self.reactor + self.battery:
            return None
        reactor_spent = min(cost, self.reactor)
        return MovementEnergy(self.reactor - reactor_spent,
                              self.battery - (cost - reactor_spent))
