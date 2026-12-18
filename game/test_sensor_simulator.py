import unittest

import pygame

from sensor_simulator import SensorSimulator


class SensorSimulatorTests(unittest.TestCase):
    def test_defaults_provide_a_playable_environment(self):
        simulator = SensorSimulator()

        self.assertEqual(
            simulator.readings(),
            {"temp": 20.0, "light": 128.0, "dir": "none"},
        )

    def test_repeat_interval_must_be_positive(self):
        with self.assertRaises(ValueError):
            SensorSimulator(repeat_interval=0)

    def test_number_keys_adjust_light_and_temperature(self):
        simulator = SensorSimulator()

        simulator.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_5))
        simulator.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_7))

        self.assertEqual(simulator.readings()["light"], 144.0)
        self.assertEqual(simulator.readings()["temp"], 21.0)

    def test_held_keys_repeat_adjustments(self):
        simulator = SensorSimulator(repeat_interval=0.1)
        keys = {pygame.K_6: True, pygame.K_8: True}

        simulator.update(0.25, keys)

        self.assertEqual(simulator.readings()["light"], 96.0)
        self.assertEqual(simulator.readings()["temp"], 18.0)

    def test_values_are_clamped_to_sensor_ranges(self):
        simulator = SensorSimulator()
        keys = {pygame.K_6: True, pygame.K_8: True}

        simulator.update(10.0, keys)
        simulator.update(10.0, keys)

        self.assertEqual(simulator.readings()["light"], 0.0)
        self.assertEqual(simulator.readings()["temp"], -20.0)

    def test_temperature_is_clamped_to_maximum(self):
        simulator = SensorSimulator()

        simulator.update(10.0, {pygame.K_7: True})

        self.assertEqual(simulator.readings()["temp"], 50.0)

    def test_tilt_keys_report_direction_while_held(self):
        simulator = SensorSimulator()

        self.assertEqual(simulator.readings({pygame.K_9: True})["dir"], "left")
        self.assertEqual(simulator.readings({pygame.K_0: True})["dir"], "right")
        self.assertEqual(simulator.readings({})["dir"], "none")

    def test_live_values_take_precedence_individually(self):
        simulator = SensorSimulator()

        readings = simulator.readings({"temp": 26, "light": None, "dir": "right"})

        self.assertEqual(readings, {"temp": 26, "light": 128.0, "dir": "right"})


if __name__ == "__main__":
    unittest.main()
