"""Record numeric PyVizzy telemetry frames carried by Sockets service for Vizzy."""
import csv
import socket
import sys
from .socket_defaults import PORT
import time


def decode_frame(frame):
    fields = frame.decode("utf-8").split("<<")
    names, values = fields[::2], fields[1::2]
    return decode_values(names, values)


def decode_values(names, values):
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
                raise ValueError(f"invalid telemetry value for {name}: {value[:120]!r}") from exc
    return names, values


def rows(sock, *, on_invalid=None):
    starts = (b"PV1BEGIN<<", b"PV2HEAD<<", b"PV2DATA<<")
    end = b"<<PV1END"
    buffer = b""
    header = None

    def first_start(data, offset=0):
        return min(((pos, marker) for marker in starts
                    if (pos := data.find(marker, offset)) >= 0), default=(-1, None))

    def invalid(error):
        if on_invalid is None:
            raise error
        on_invalid(error)

    while True:
        chunk = sock.recv(4096)
        if not chunk:
            if first_start(buffer)[0] >= 0:
                invalid(ValueError("connection closed during telemetry frame"))
            return
        buffer += chunk
        while True:
            offset, start = first_start(buffer)
            if start is None:
                buffer = buffer[-(max(map(len, starts)) - 1):]
                break
            buffer = buffer[offset:]
            split = buffer.find(end, len(start))
            next_frame, _ = first_start(buffer, len(start))
            if next_frame >= 0 and (split < 0 or next_frame < split):
                invalid(ValueError("incomplete telemetry frame before next sample"))
                buffer = buffer[next_frame:]
                continue
            if split < 0:
                if len(buffer) > 65536:
                    invalid(ValueError("oversized telemetry frame"))
                    buffer = buffer[-(len(start)-1):]
                break
            frame = buffer[len(start):split]
            buffer = buffer[split + len(end):]
            try:
                if start == b"PV2HEAD<<":
                    names = frame.decode("utf-8").split("<<")
                    if not all(name.isidentifier() for name in names) or len(set(names)) != len(names):
                        raise ValueError("invalid telemetry header")
                    header = names
                    continue
                if start == b"PV2DATA<<":
                    if header is None:
                        continue
                    row = decode_values(header, frame.decode("utf-8").split("<<"))
                else:
                    row = decode_frame(frame)
            except ValueError as exc:
                invalid(exc)
            else:
                yield row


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
        invalid_count = 0
        first_error = None

        def report_invalid(error):
            nonlocal invalid_count, first_error
            invalid_count += 1
            if first_error is None:
                first_error = str(error)
                print(f"Skipped an invalid telemetry frame: {error}", file=sys.stderr, flush=True)

        with path.open("x", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            last_update = 0.0
            for count, (names, values) in enumerate(rows(sock, on_invalid=report_invalid), 1):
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
            if header is None:
                detail = f": {first_error}" if first_error else ""
                raise ValueError(f"connection closed before a valid telemetry sample{detail}")
            if invalid_count:
                print(f"Skipped {invalid_count} invalid telemetry frame(s).", file=sys.stderr, flush=True)
