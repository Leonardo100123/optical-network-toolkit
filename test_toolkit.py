import unittest
from optical_toolkit import link_budget, frequency_grid, wavelength_nm


class ToolkitTests(unittest.TestCase):
    def test_budget(self):
        result = link_budget(0, 80, 0.2, 1, 1, 0, -25, 3)
        self.assertEqual(result.passive_loss_db, 18)
        self.assertEqual(result.predicted_rx_dbm, -18)
        self.assertEqual(result.remaining_margin_db, 4)
        self.assertTrue(result.meets_target)

    def test_insufficient_margin(self):
        self.assertFalse(link_budget(0, 100, 0.25, rx_sensitivity_dbm=-20).meets_target)

    def test_amplifier(self):
        self.assertAlmostEqual(link_budget(0, 100, 0.2, amplifier_gain_db=15).predicted_rx_dbm, -5)

    def test_invalid_distance(self):
        with self.assertRaises(ValueError):
            link_budget(0, -10, 0.2)

    def test_grid(self):
        self.assertEqual(frequency_grid("191.3", "191.5", "50"),
                         [191.3, 191.35, 191.4, 191.45, 191.5])

    def test_unaligned_grid(self):
        self.assertEqual(frequency_grid("191.3", "191.42", "50"),
                         [191.3, 191.35, 191.4])

    def test_invalid_spacing(self):
        with self.assertRaises(ValueError):
            frequency_grid(191, 192, 0)

    def test_wavelength(self):
        self.assertAlmostEqual(wavelength_nm(193.1), 1552.524381, places=5)


if __name__ == "__main__":
    unittest.main()
