"""Record numeric PyVizzy telemetry frames carried by Sockets service for Vizzy."""
import csv
import socket
from .socket_defaults import PORT
import time


def rows(sock):
    start, end = b"PV1BEGIN<<", b"<<PV1END"
    buffer = b""
    while True:
        chunk = sock.recv(4096)
        if not chunk:
            if start in buffer:
                raise ValueError("connection closed during telemetry frame")
            return
        buffer += chunk
        while start in buffer:
            buffer = buffer[buffer.index(start):]
            split = buffer.find(end, len(start))
            if split < 0:
                if len(buffer) > 65536:
                    raise ValueError("oversized telemetry frame")
                break
            fields = buffer[len(start):split].decode("utf-8").split("<<")
            names, values = fields[::2], fields[1::2]
            if len(names) != len(values) or len(set(names)) != len(names) or not all(n.isidentifier() for n in names):
                raise ValueError("invalid telemetry fields")
            for index, (name, value) in enumerate(zip(names, values)):
                boolean = value.strip().lower()
                if boolean in ("true", "false"):
                    values[index] = "1" if boolean == "true" else "0"
                else:
                    try:
                        float(value)
                    except ValueError as exc:
                        raise ValueError(f"invalid telemetry value for {name}: {value!r}") from exc
            yield names, values
            buffer = buffer[split + len(end):]
        if start not in buffer:
            buffer = buffer[-(len(start)-1):]


def record(path, *, wait=False):
    if path.exists():
        raise FileExistsError(f"choose a new CSV filename: {path}")
    while True:
        try:
            connection = socket.create_connection(("127.0.0.1", PORT), timeout=5)
            break
        except ConnectionRefusedError:
            if not wait:
                raise
            time.sleep(0.5)
    with connection as sock:
        sock.settimeout(None)
        header = None
        print("Connected. Waiting for PyVizzy telemetry. Ctrl+C stops recording.", flush=True)
        with path.open("x", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            last_update = 0.0
            for count, (names, values) in enumerate(rows(sock), 1):
                if header is None:
                    header = names
                    writer.writerow(names)
                if names != header:
                    raise ValueError("telemetry columns changed during flight")
                writer.writerow(values)
                stream.flush()
                now = time.monotonic()
                if count == 1 or now - last_update >= 5:
                    print(f"Recording {path.name}: {count} rows saved", flush=True)
                    last_update = now
