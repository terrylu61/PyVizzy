from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
import xml.etree.ElementTree as ET

from .generator import write_xml


class CraftError(Exception):
    pass


def bindable_parts(tree):
    return [part for part in tree.findall(".//Part")
            if part.find("FlightProgram") is not None or part.find("CommandPod") is not None]


def inject_in_place(source: Path, program: ET.Element, part_id=None) -> None:
    source = source.resolve(strict=True)
    original = source.read_bytes()
    backup = source.with_suffix(source.suffix + ".bak")
    with NamedTemporaryFile(dir=source.parent, delete=False) as stream:
        staged = Path(stream.name)
    try:
        inject_program_copy(source, program, staged, part_id)
        ET.parse(staged)
        if source.read_bytes() != original:
            raise CraftError("craft changed during build; retry with the latest save")
        try:
            with backup.open("xb") as stream:
                stream.write(original)
        except FileExistsError:
            if not backup.is_file() or backup.stat().st_size == 0:
                raise CraftError(f"invalid backup: {backup}")
        staged.replace(source)
    finally:
        staged.unlink(missing_ok=True)


def inject_program_copy(craft_path: str | Path, program: ET.Element, output_path: str | Path, part_id: str | None = None) -> Path:
    """Replace a Program inside a copied craft; the source is never written."""
    source = Path(craft_path).resolve()
    output = Path(output_path).resolve()
    if source == output or (output.exists() and source.samefile(output)):
        raise CraftError("output craft must be a different path; the original is never overwritten")
    tree = ET.parse(source, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True, insert_pis=True)))
    root = tree.getroot()
    candidates = []
    for part in bindable_parts(root):
        if part_id is not None and part.get("id") != str(part_id):
            continue
        flight_program = part.find("FlightProgram")
        if flight_program is None and part_id is not None:
            flight_program = ET.SubElement(part, "FlightProgram", powerConsumptionPerInstruction="0.01",
                                           broadcastPowerConsumptionPerByte="0.1")
        if flight_program is not None:
            candidates.append((part, flight_program))
    if not candidates:
        detail = f" on part {part_id}" if part_id is not None else ""
        raise CraftError(f"no FlightProgram found{detail}")
    if len(candidates) != 1:
        ids = ", ".join(part.get("id", "?") for part, _ in candidates)
        raise CraftError(f"multiple FlightProgram parts found ({ids}); pass --part-id")
    _, flight_program = candidates[0]
    old_program = flight_program.find("Program")
    insert_at = list(flight_program).index(old_program) if old_program is not None else len(flight_program)
    if old_program is not None:
        flight_program.remove(old_program)
    flight_program.insert(insert_at, deepcopy(program))
    write_xml(root, output)
    return output

