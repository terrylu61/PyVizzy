"""Local binding editor for the same project file used by the VS Code task."""
from datetime import datetime
import subprocess
import sys
import json
import tkinter as tk
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import NamedTemporaryFile
from tkinter import filedialog, messagebox, ttk



from .craft import bindable_parts
from .ui_text import strings


def run(project, language="auto"):
    s = strings(language)
    project = project.resolve()
    root = tk.Tk()
    root.title(s["window_title"])
    frame = ttk.Frame(root, padding=20)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(1, weight=1)
    root.minsize(650, 300)
    craft, source, target, status = [tk.StringVar() for _ in range(4)]
    config = json.loads(project.read_text(encoding="utf-8-sig"))
    craft.set(str((project.parent / Path(config["craft"]).expanduser()).resolve()))
    labels = {}

    worker = None
    recording = tk.StringVar()
    recording_path = None

    def stop_recording():
        nonlocal worker
        if worker is not None and worker.poll() is None:
            worker.terminate()
            worker.wait()
        worker = None
        recording.set(s["recorder_stopped"])
        stop_button.configure(state="disabled")

    def monitor(process, output, error_output):
        if worker is not process:
            return
        code = process.poll()
        if code is None:
            active = output.exists() and output.stat().st_size > 0
            recording.set((s["recorder_active"] if active else s["recorder_waiting"]) + output.name)
            root.after(500, monitor, process, output, error_output)
        else:
            recording.set((s["recorder_done"] if code == 0 else s["recorder_failed"]) + output.name)
            stop_button.configure(state="disabled")
            if code != 0:
                detail = error_output.read_text(encoding="utf-8", errors="replace").strip()
                if detail:
                    messagebox.showerror(s["error_title"], f"{output.name}\n\n{detail}", parent=root)

    def start_recording(craft_path):
        nonlocal worker, recording_path
        if worker is not None and worker.poll() is None:
            if recording_path == craft_path:
                return
            stop_recording()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        directory = project.parent / "telemetry"
        directory.mkdir(exist_ok=True)
        output = directory / f"{craft_path.stem}_{stamp}.csv"
        error_output = output.with_suffix(".recorder.log")
        with error_output.open("xb") as errors:
            worker = subprocess.Popen(
                [sys.executable, "-X", "utf8", "-m", "pyvizzy", "record", "--wait", "-o", str(output)],
                cwd=Path(__file__).resolve().parents[1], stderr=errors,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        recording_path = craft_path
        stop_button.configure(state="normal")
        monitor(worker, output, error_output)

    def scan():
        labels.clear()
        target.set("")
        host_box.configure(values=[])
        try:
            for part in bindable_parts(ET.parse(craft.get())):
                pid = part.attrib["id"]
                prog = part.find("FlightProgram/Program")
                label = f'{pid} · {part.get("partType", "")} · {prog.get("name", "") if prog is not None else ""}'
                labels[label] = pid
            host_box.configure(values=list(labels))
            match_source()
            status.set(s["status_pick"] if labels else s["status_no_hosts"])
        except (OSError, ET.ParseError, KeyError) as exc:
            status.set(str(exc))

    def match_source(*_):
        name = source.get()
        pid = next((v for k, v in config["hosts"].items()
                    if (project.parent / k).resolve() == (project.parent / name).resolve()), None)
        for label, value in labels.items():
            if value == pid:
                target.set(label)
                return
        target.set(next(iter(labels)) if len(labels) == 1 else "")

    def browse(is_craft):
        path = filedialog.askopenfilename(initialdir=str(Path(craft.get()).parent if is_craft else project.parent),
                                          filetypes=[(s["filetype_craft"], "*.xml") if is_craft
                                                     else (s["filetype_python"], "*.py")])
        if path:
            (craft if is_craft else source).set(path)
            if is_craft:
                scan()
            else:
                match_source()

    def save(build=False):
        try:
            path = (project.parent / source.get()).resolve(strict=True)
            if not path.is_file() or path.suffix.lower() != ".py" or target.get() not in labels:
                raise ValueError(s["error_pick"])
            pid = labels[target.get()]
            if pid not in [p.get("id") for p in bindable_parts(ET.parse(craft.get()))]:
                raise ValueError(s["error_host_changed"])
            previous = config["hosts"]
            changed = Path(craft.get()).resolve() != (project.parent / Path(config["craft"]).expanduser()).resolve()
            if changed and not messagebox.askyesno(s["switch_title"], s["switch_text"]):
                return
            hosts = {} if changed else dict(previous)
            for key, value in list(hosts.items()):
                if (project.parent / key).resolve() == path:
                    del hosts[key]
                elif value == pid:
                    if not messagebox.askyesno(s["replace_title"],
                                               s["replace_text"].format(pid=pid, key=key, name=path.name)):
                        return
                    del hosts[key]
            try:
                key = path.relative_to(project.parent).as_posix()
            except ValueError:
                key = str(path)
            hosts[key] = pid
            updated = dict(config, craft=craft.get() if changed else config["craft"], hosts=hosts)
            if json.loads(project.read_text(encoding="utf-8-sig")) != config:
                raise ValueError(s["error_config_changed"])
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=project.parent, delete=False) as tmp:
                json.dump(updated, tmp, ensure_ascii=False, indent=2)
            Path(tmp.name).replace(project)
            config.update(updated)
            files.configure(values=list(hosts))
            source.set(key)
            status.set(s["status_bound"].format(name=path.name, pid=pid))
            if build:
                result = subprocess.run(
                    [sys.executable, "-X", "utf8", "-m", "pyvizzy", "build", str(path),
                     "--project", str(project)], cwd=Path(__file__).resolve().parents[1],
                    capture_output=True, encoding="utf-8",
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                if result.returncode:
                    raise ValueError((result.stderr or result.stdout).strip())
                status.set(s["status_written"].format(name=path.name, craft=Path(craft.get()).name, pid=pid))
                compiled = path.parent / "generated" / path.with_suffix(".xml").name
                if ET.parse(compiled).find(".//SentSockets") is not None:
                    start_recording(Path(craft.get()).resolve())
        except (OSError, ValueError, ET.ParseError) as exc:
            messagebox.showerror(s["error_title"], str(exc))

    ttk.Label(frame, text=s["heading"], font=("Segoe UI", 18)).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 14))
    for row, title in enumerate([s["label_craft"], s["label_source"], s["label_host"]], 1):
        ttk.Label(frame, text=title).grid(row=row, column=0, sticky="w", padx=(0, 12))
    ttk.Entry(frame, textvariable=craft, state="readonly").grid(row=1, column=1, sticky="ew")
    files = ttk.Combobox(frame, textvariable=source, values=list(config["hosts"]), state="readonly")
    files.grid(row=2, column=1, sticky="ew", pady=8)
    files.bind("<<ComboboxSelected>>", match_source)
    host_box = ttk.Combobox(frame, textvariable=target, state="readonly")
    host_box.grid(row=3, column=1, sticky="ew")
    for row, flag in [(1, True), (2, False)]:
        ttk.Button(frame, text=s["browse"], command=lambda f=flag: browse(f)).grid(row=row, column=2, padx=8)
    buttons = ttk.Frame(frame)
    buttons.grid(row=4, column=1, sticky="w", pady=14)
    ttk.Button(buttons, text=s["save"], command=save).pack(side="left")
    ttk.Button(buttons, text=s["save_build"], command=lambda: save(True)).pack(side="left", padx=8)
    ttk.Label(frame, textvariable=status).grid(row=5, column=0, columnspan=3, sticky="w")
    stop_button = ttk.Button(buttons, text=s["stop"], command=stop_recording, state="disabled")
    stop_button.pack(side="left")
    ttk.Label(frame, textvariable=recording).grid(row=6, column=0, columnspan=3, sticky="w")
    def close():
        stop_recording()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", close)
    source.set(next(iter(config["hosts"]), ""))
    scan()
    root.mainloop()
