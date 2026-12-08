import unittest

from cyberstorm.movement_energy import MovementEnergy


class MovementEnergyTests(unittest.TestCase):
    def test_move_spends_reactor_energy_and_preserves_battery(self):
        self.assertEqual(MovementEnergy(94, 120).spend(5), MovementEnergy(89, 120))

    def test_action_draws_battery_for_the_reactor_shortfall(self):
        self.assertEqual(MovementEnergy(4, 120).spend(10), MovementEnergy(0, 114))

    def test_action_can_spend_all_available_energy(self):
        self.assertEqual(MovementEnergy(4, 6).spend(10), MovementEnergy(0, 0))

    def test_unaffordable_action_preserves_both_reserves(self):
        energy = MovementEnergy(4, 5)
        self.assertIsNone(energy.spend(10))
        self.assertEqual(energy, MovementEnergy(4, 5))
