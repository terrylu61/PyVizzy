from typing import Any


class _Game:
    def exp(self, x: float) -> float:
        raise RuntimeError("game.exp() is a compile-time PyVizzy intrinsic")

    def __getattr__(self, name: str) -> Any:
        raise RuntimeError("game properties are compile-time PyVizzy intrinsics")


game = _Game()
