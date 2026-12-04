from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from .compiler import Compiler
from .craft import CraftError, inject_in_place, inject_program_copy
from .errors import CompileError


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="pyvizzy", description="Compile a small Python subset to Vizzy XML")
    sub = root.add_subparsers(dest="command", required=True)
    recorder = sub.add_parser("record", help="record local flight telemetry to a new CSV")
    recorder.add_argument("-o", "--output", type=Path, required=True)
    recorder.add_argument("--wait", action="store_true", help="wait for the game to open the telemetry port")
    gui = sub.add_parser("bindings", help="open the host binding editor")
    gui.add_argument("--project", type=Path, default=Path("pyvizzy.json"))
    gui.add_argument("--lang", choices=("auto", "en", "zh"), default="auto",
                     help="window language; auto follows the system")
    build = sub.add_parser("build", help="compile the active source for its configured host")
    build.add_argument("source", type=Path)
    build.add_argument("--project", type=Path, default=Path("pyvizzy.json"))
    compile_cmd = sub.add_parser("compile", help="compile Python source")
    compile_cmd.add_argument("source", type=Path)
    compile_cmd.add_argument("-o", "--output", type=Path, required=True, help="standalone Program XML output")
    compile_cmd.add_argument("--name", help="Vizzy program name (defaults to source stem)")
    compile_cmd.add_argument("--inject", type=Path, metavar="CRAFT", help="also inject into a craft copy")
    mode = compile_cmd.add_mutually_exclusive_group()
    mode.add_argument("--craft-output", type=Path, metavar="COPY", help="write a craft copy")
    mode.add_argument("--in-place", action="store_true", help="update the selected craft with a first-build backup")
    compile_cmd.add_argument("--part-id", help="target FlightProgram part when the craft has several")
    return root


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "record":
            from .recorder import record
            try:
                record(args.output, wait=args.wait)
            except KeyboardInterrupt:
                print("Recording stopped.")
            except (ValueError, OSError) as exc:
                print(f"Recording failed: {exc}", file=sys.stderr)
                return 1
            return 0
        if args.command == "bindings":
            from .bindings import run
            run(args.project, args.lang)
            return 0
        if args.command == "build":
            project = args.project.resolve()
            config = json.loads(project.read_text(encoding="utf-8-sig"))
            if not isinstance(config, dict) or not isinstance(config.get("craft"), str) or not isinstance(config.get("hosts"), dict):
                raise CraftError("project must specify a craft path and a hosts mapping")
            bindings = {}
            used_ids = set()
            for filename, part in config["hosts"].items():
                path = (project.parent / filename).resolve()
                if not isinstance(part, str) or not part.isdecimal() or part in used_ids or path in bindings:
                    raise CraftError(f"invalid or duplicate host binding for {filename}")
                bindings[path] = part
                used_ids.add(part)
            source = args.source.resolve()
            if source not in bindings:
                raise CraftError(f"no host binding for {source.name} in {project.name}")
            craft = project.parent / Path(config["craft"]).expanduser()
            output = source.parent / "generated" / source.with_suffix(".xml").name
            args = argparse.Namespace(source=source, inject=craft, output=output, in_place=True,
                                      craft_output=None, name=None, part_id=bindings[source])
        if bool(args.inject) != bool(args.craft_output or args.in_place):
            parser().error("--inject requires --craft-output or --in-place")
        paths = [args.source, args.output]
        if args.inject:
            paths.append(args.inject)
            paths.append(args.craft_output or Path(str(args.inject.resolve()) + ".bak"))
        for index, path in enumerate(paths):
            for other in paths[:index]:
                if path.resolve() == other.resolve() or (
                    path.exists() and other.exists() and path.samefile(other)
                ):
                    raise CraftError(f"input and output paths must be distinct: {path} and {other}")
        source = args.source.read_text(encoding="utf-8")
        compilation = Compiler(args.name or args.source.stem).compile(source, str(args.source))
        compilation.write(args.output)
        print(f"Compiled {args.source} -> {args.output} ({len(compilation.variables)} variables)")
        if args.in_place:
            inject_in_place(args.inject, compilation.program, args.part_id)
            print(f"Updated {args.inject} (part {args.part_id or 'auto'})")
        elif args.inject:
            inject_program_copy(args.inject, compilation.program, args.craft_output, args.part_id)
            print(f"Injected a copy -> {args.craft_output} (source craft unchanged)")
        return 0
    except (OSError, CompileError, CraftError, ET.ParseError, json.JSONDecodeError) as exc:
        print(f"pyvizzy: error: {exc}", file=sys.stderr)
        return 1

