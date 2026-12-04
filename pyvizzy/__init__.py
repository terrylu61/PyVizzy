"""Public names understood by the PyVizzy compiler.

Source files are parsed, not executed. These stubs make editor tooling and
ordinary Python imports pleasant without pretending to simulate the game.
"""

from typing import Any, Callable, Optional, TypeVar, Union

from ._game import game as game

__version__ = "0.1.0"

F = TypeVar("F", bound=Callable[..., Any])


def event(name: str) -> Callable[[F], F]:
    """Mark a function as a Vizzy event handler."""
    def decorate(function: F) -> F:
        return function
    return decorate


def FlightStart(function: Optional[F] = None) -> Union[F, Callable[[F], F]]:
    """Short form supporting both ``@FlightStart`` and ``@FlightStart()``."""
    if function is None:
        return lambda decorated: decorated
    return function


def wait(seconds: float) -> None:
    raise RuntimeError("wait() is a compile-time PyVizzy intrinsic")


def log(value: Any) -> None:
    """Append a value to the current part's Vizzy Local Log."""
    raise RuntimeError("log() is a compile-time PyVizzy intrinsic")


def display(value: Any, duration: float = 7) -> None:
    raise RuntimeError("display() is a compile-time PyVizzy intrinsic")


def set_target(name: str) -> None:
    """Select a named navigation target in Juno's flight map."""
    raise RuntimeError("set_target() is a compile-time PyVizzy intrinsic")


def lock_nav_sphere(mode: str, direction: Any = None) -> None:
    """Set Juno's nav-sphere lock. Vector mode takes a game vector."""
    raise RuntimeError("lock_nav_sphere() is a compile-time PyVizzy intrinsic")


def set_target_heading(property_name: str, value: float) -> None:
    """Steer toward a target heading/pitch, e.g. set_target_heading("heading", 90)."""
    raise RuntimeError("set_target_heading() is a compile-time PyVizzy intrinsic")


def set_time_mode(mode: str) -> None:
    """Set the Vizzy time mode. Use Normal for real-time (1x) flight."""
    raise RuntimeError("set_time_mode() is a compile-time PyVizzy intrinsic")


def set_input(name: str, value: float) -> None:
    """Set a control channel, e.g. set_input("throttle", 1)."""
    raise RuntimeError("set_input() is a compile-time PyVizzy intrinsic")


def activate_group(group: int, state: bool = True) -> None:
    """Set a craft activation group on or off. Omitting state turns it on."""
    raise RuntimeError("activate_group() is a compile-time PyVizzy intrinsic")


def activate_stage() -> None:
    """Advance to the next stage."""
    raise RuntimeError("activate_stage() is a compile-time PyVizzy intrinsic")


def wait_until(condition: Any) -> None:
    """Block until a boolean condition becomes true."""
    raise RuntimeError("wait_until() is a compile-time PyVizzy intrinsic")


def telemetry_start():
    raise RuntimeError("telemetry_start is a Vizzy compiler intrinsic")


def telemetry(**fields):
    raise RuntimeError("telemetry is a Vizzy compiler intrinsic")
