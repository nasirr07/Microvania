import pygame


class SensorSimulator:
    DEFAULT_TEMPERATURE = 20.0
    DEFAULT_LIGHT = 128.0
    TEMPERATURE_STEP = 1.0
    LIGHT_STEP = 16.0
    MIN_TEMPERATURE = -20.0
    MAX_TEMPERATURE = 50.0
    MAX_LIGHT = 255.0
    REPEAT_INTERVAL = 0.1

    ADJUSTMENT_KEYS = {
        pygame.K_5: ("light", LIGHT_STEP),
        pygame.K_6: ("light", -LIGHT_STEP),
        pygame.K_7: ("temp", TEMPERATURE_STEP),
        pygame.K_8: ("temp", -TEMPERATURE_STEP),
    }

    def __init__(self, repeat_interval=REPEAT_INTERVAL):
        if repeat_interval <= 0:
            raise ValueError("repeat_interval must be positive")

        self.temperature = self.DEFAULT_TEMPERATURE
        self.light = self.DEFAULT_LIGHT
        self.repeat_interval = repeat_interval
        self._repeat_timers = {
            key: repeat_interval for key in self.ADJUSTMENT_KEYS
        }

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN or event.key not in self.ADJUSTMENT_KEYS:
            return

        sensor, amount = self.ADJUSTMENT_KEYS[event.key]
        self._adjust(sensor, amount)
        self._repeat_timers[event.key] = self.repeat_interval

    def update(self, dt, keys):
        for key, (sensor, amount) in self.ADJUSTMENT_KEYS.items():
            if not self._is_pressed(keys, key):
                self._repeat_timers[key] = self.repeat_interval
                continue

            self._repeat_timers[key] -= max(0.0, dt)
            while self._repeat_timers[key] <= 0:
                self._adjust(sensor, amount)
                self._repeat_timers[key] += self.repeat_interval

    def readings(self, live_data=None, keys=None):
        if keys is None and live_data and any(
            key in live_data for key in (pygame.K_9, pygame.K_0)
        ):
            keys, live_data = live_data, None

        keys = keys or {}
        readings = {
            "temp": self.temperature,
            "light": self.light,
            "dir": (
                "left"
                if self._is_pressed(keys, pygame.K_9)
                else "right"
                if self._is_pressed(keys, pygame.K_0)
                else "none"
            ),
        }
        if live_data:
            for sensor in readings:
                if live_data.get(sensor) is not None:
                    readings[sensor] = live_data[sensor]
        return readings

    def _adjust(self, sensor, amount):
        if sensor == "temp":
            self.temperature = max(
                self.MIN_TEMPERATURE,
                min(self.MAX_TEMPERATURE, self.temperature + amount),
            )
        else:
            self.light = max(0.0, min(self.MAX_LIGHT, self.light + amount))

    @staticmethod
    def _is_pressed(keys, key):
        if isinstance(keys, dict):
            return keys.get(key, False)
        return bool(keys[key])
