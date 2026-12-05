from typing import Any


class _QueryNamespace:
    def __getattr__(self, name: str) -> Any:
        raise RuntimeError("game properties are compile-time PyVizzy intrinsics")


class _Game(_QueryNamespace):
    def exp(self, x: float) -> float:
        raise RuntimeError("game.exp() is a compile-time PyVizzy intrinsic")


game = _Game()

Altitude = _QueryNamespace()
Atmosphere = _QueryNamespace()
Craft = _QueryNamespace()
Fuel = _QueryNamespace()
Input = _QueryNamespace()
Misc = _QueryNamespace()
Name = _QueryNamespace()
Nav = _QueryNamespace()
Orbit = _QueryNamespace()
Part = _QueryNamespace()
Performance = _QueryNamespace()
Planet = _QueryNamespace()
Target = _QueryNamespace()
Terrain = _QueryNamespace()
Time = _QueryNamespace()
Vel = _QueryNamespace()
