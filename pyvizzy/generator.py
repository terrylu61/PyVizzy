"""Vizzy XML construction helpers.

The spellings here follow XML emitted by Juno craft/program samples. Keeping
them in one module makes schema review against future game files mechanical.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET


PROPERTY_MAP = {
    "game.time_since_launch": ("Time.TimeSinceLaunch", "prop-time"),
    "game.total_time": ("Time.TotalTime", "prop-time"),
    "game.frame_delta_time": ("Time.FrameDeltaTime", "prop-time"),
    "game.altitude_agl": ("Altitude.AGL", "prop-altitude"),
    "game.altitude_asl": ("Altitude.ASL", "prop-altitude"),
    "game.surface_velocity": ("Vel.SurfaceVelocity", "prop-velocity"),
    "game.orbit_velocity": ("Vel.OrbitVelocity", "prop-velocity"),
    "game.vertical_velocity": ("Vel.VerticalSurfaceVelocity", "prop-velocity"),
    "game.mass": ("Performance.Mass", "prop-performance"),
    "game.throttle": ("Input.Throttle", "prop-input"),
    "game.planet": ("Orbit.Planet", "prop-name"),
}


def element(tag: str, **attrs) -> ET.Element:
    return ET.Element(tag, {key: str(value) for key, value in attrs.items()})


def constant(value) -> ET.Element:
    if isinstance(value, bool):
        spelling = str(value).lower()
        return element("Constant", style=spelling, bool=spelling)
    if isinstance(value, (int, float)):
        return element("Constant", number=repr(value))
    if isinstance(value, str):
        return element("Constant", text=value)
    raise TypeError(f"unsupported constant: {value!r}")


def variable(name: str) -> ET.Element:
    return element("Variable", list="false", local="false", variableName=name)


def property_element(source_name: str) -> ET.Element:
    prop, style = PROPERTY_MAP[source_name]
    return element("CraftProperty", property=prop, style=style)


def indent(root: ET.Element, level: int = 0) -> None:
    pad = "\n" + "  " * level
    if len(root):
        if not root.text or not root.text.strip():
            root.text = pad + "  "
        for child in root:
            indent(child, level + 1)
        if not root[-1].tail or not root[-1].tail.strip():
            root[-1].tail = pad
    if level and (not root.tail or not root.tail.strip()):
        root.tail = pad


def xml_text(root: ET.Element) -> str:
    copied = deepcopy(root)
    indent(copied)
    body = ET.tostring(copied, encoding="unicode", short_empty_elements=True)
    return '<?xml version="1.0" encoding="utf-8"?>\n' + body + "\n"


def write_xml(root: ET.Element, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="\n") as stream:
        stream.write(xml_text(root))

