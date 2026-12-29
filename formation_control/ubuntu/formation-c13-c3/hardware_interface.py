"""Offline-only contract. No physical driver or ROS publisher is provided."""
from dataclasses import dataclass
from math import isfinite
@dataclass(frozen=True)
class DriveCommand:
    speed_mps: float
    steering_rad: float

class HardwareAdapter:
    def execute(self, command: DriveCommand):
        raise NotImplementedError("Physical driver and independent safety interlock required")
