import unittest

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError
from pyvizzy.recorder import rows


class ChunkedSocket:
    def __init__(self, data):
        self.chunks = iter(data[i:i + 7] for i in range(0, len(data), 7))

    def recv(self, size):
        return next(self.chunks, b"")


class CompactTelemetryTests(unittest.TestCase):
    def test_old_and_new_frames_with_late_connection(self):
        stream = (b"PV2DATA<<0<<0<<PV1END"
                  b"PV2HEAD<<time<<ready<<PV1END"
                  b"PV2DATA<<1<<true<<PV1END"
                  b"PV2HEAD<<time<<ready<<PV1END"
                  b"PV2DATA<<2<<false<<PV1END"
                  b"PV1BEGIN<<time<<3<<ready<<1<<PV1END")
        self.assertEqual(list(rows(ChunkedSocket(stream))),
                         [(["time", "ready"], [str(i), ready])
                          for i, ready in ((1, "1"), (2, "0"), (3, "1"))])

    def test_data_frame_omits_field_names(self):
        program = compile_source("@FlightStart\ndef main():\n    telemetry(time=1, ready=True)").program
        header = program.find(".//If/Instructions")
        self.assertEqual([n.get("text") for n in header.findall("SetList/Constant")],
                         ["PV2HEAD", "time", "ready", "PV1END"])
        self.assertEqual([n.get("text") for n in program.findall("./Instructions/SetList/Constant")],
                         ["PV2DATA", None, None, "PV1END"])

    def test_schema_changes_are_rejected(self):
        with self.assertRaisesRegex(CompileError, "same fields"):
            compile_source("@FlightStart\ndef main():\n    telemetry(a=1)\n    telemetry(b=2)")
