"""Public names understood by the PyVizzy compiler.

Source files are parsed, not executed. These stubs make editor tooling and
ordinary Python imports pleasant without pretending to simulate the game.
"""

from typing import Any, Callable, Optional, TypeVar, Union

from ._game import game as game
from ._game import (
    Altitude as Altitude,
    Atmosphere as Atmosphere,
    Craft as Craft,
    Fuel as Fuel,
    Input as Input,
    Misc as Misc,
    Name as Name,
    Nav as Nav,
    Orbit as Orbit,
    Part as Part,
    Performance as Performance,
    Planet as Planet,
    Target as Target,
    Terrain as Terrain,
    Time as Time,
    Vel as Vel,
)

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


def ActivationGroup(group: int, /) -> bool:
    """Read the state of a craft activation group."""
    raise RuntimeError("ActivationGroup() is a compile-time PyVizzy intrinsic")


def Raycast(arg1: Any, arg2: Any, /) -> Any:
    raise RuntimeError("Raycast() is a compile-time PyVizzy intrinsic")


class _Set:
    Input = staticmethod(set_input)
    Target = staticmethod(set_target)
    TargetHeading = staticmethod(set_target_heading)
    NavSphere = staticmethod(lock_nav_sphere)
    ActivateGroup = staticmethod(activate_group)
    TimeMode = staticmethod(set_time_mode)

    @staticmethod
    def NavVector(direction: Any, /) -> None:
        """Lock the nav sphere to a Vizzy vector."""
        lock_nav_sphere("Vector", direction)


class _Vector:
    def __call__(self, x: float, y: float, z: float, /) -> Any:
        raise RuntimeError("vec() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def x(vector: Any, /) -> float:
        raise RuntimeError("vec.x() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def y(vector: Any, /) -> float:
        raise RuntimeError("vec.y() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def z(vector: Any, /) -> float:
        raise RuntimeError("vec.z() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def length(vector: Any, /) -> float:
        """Return the Euclidean length of a vector."""
        raise RuntimeError("vec.length() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def norm(vector: Any, /) -> Any:
        """Normalize a vector to unit length."""
        raise RuntimeError("vec.norm() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def angle(a: Any, b: Any, /) -> float:
        """Return the angle between two vectors in degrees."""
        raise RuntimeError("vec.angle() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def clamp(vector: Any, limit: Any, /) -> Any:
        """Limit the vector's length to a number or the length of another vector."""
        raise RuntimeError("vec.clamp() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def cross(a: Any, b: Any, /) -> Any:
        """Return the cross product of two vectors."""
        raise RuntimeError("vec.cross() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def dot(a: Any, b: Any, /) -> float:
        raise RuntimeError("vec.dot() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def dist(a: Any, b: Any, /) -> float:
        """Return the Euclidean distance between two points."""
        raise RuntimeError("vec.dist() is a compile-time PyVizzy intrinsic")

    @staticmethod
    def min(a: Any, b: Any, /) -> Any:
        """Return the component-wise minimum of two vectors."""
        raise RuntimeError("vec.min() is a compile-time PyVizzy intrinsic")


Set = _Set()
ActivateStage = activate_stage
vec = _Vector()
