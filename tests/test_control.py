import unittest

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


SOURCE = """
@FlightStart
def main():
    set_target_heading("heading", 90)
    set_target_heading("pitch", 60)
    set_input("throttle", 1)
    wait_until(game.read("Part.Mass", 252) < 301)
    activate_group(7)
    activate_stage()
"""


class ControlInstructionTests(unittest.TestCase):
    def setUp(self):
        self.event = compile_source(SOURCE, "Launch").program.find("Instructions")

    def test_block_sequence(self):
        tags = [block.tag for block in self.event]
        self.assertEqual(tags, [
            "Event", "SetTargetHeading", "SetTargetHeading", "SetInput",
            "WaitUntil", "SetActivationGroup", "ActivateStage",
        ])

    def test_target_heading_spellings(self):
        heading, pitch = self.event.findall("SetTargetHeading")
        self.assertEqual((heading.get("style"), heading.get("property")), ("set-heading", "heading"))
        self.assertEqual(heading[0].get("number"), "90")
        self.assertEqual((pitch.get("style"), pitch.get("property")), ("set-heading", "pitch"))
        self.assertEqual(pitch[0].get("number"), "60")

    def test_set_target_name(self):
        program = compile_source('''
target_name = "Drone Ship"

@FlightStart
def main():
    set_target("Drone Ship")
    set_target(target_name)
''').program
        literal, variable = program.findall("Instructions/SetTarget")
        self.assertEqual(literal.get("style"), "set-target")
        self.assertEqual(literal[0].get("text"), "Drone Ship")
        self.assertEqual(variable[0].get("variableName"), "target_name")

    def test_set_input_throttle(self):
        throttle = self.event.find("SetInput")
        self.assertEqual((throttle.get("style"), throttle.get("input")), ("set-input", "throttle"))
        self.assertEqual(throttle[0].get("number"), "1")

    def test_wait_until_part_mass_comparison(self):
        wait_until = self.event.find("WaitUntil")
        self.assertEqual(wait_until.get("style"), "wait-until")
        comparison = wait_until[0]
        self.assertEqual((comparison.tag, comparison.get("op")), ("Comparison", "l"))
        prop = comparison[0]
        self.assertEqual((prop.tag, prop.get("property"), prop.get("style")), ("CraftProperty", "Part.Mass", "part"))
        self.assertEqual(prop[0].get("number"), "252")
        self.assertEqual(comparison[1].get("number"), "301")

    def test_activate_group(self):
        group = self.event.find("SetActivationGroup")
        self.assertEqual(group.get("style"), "set-ag")
        self.assertEqual(group[0].get("number"), "7")
        self.assertEqual((group[1].get("style"), group[1].get("bool")), ("true", "true"))

    def test_activate_group_with_explicit_state(self):
        program = compile_source("""
enabled = True

@FlightStart
def main():
    activate_group(8, False)
    activate_group(10, enabled)
""").program
        off, dynamic = program.findall(".//SetActivationGroup")
        self.assertEqual((off[0].get("number"), off[1].get("bool")), ("8", "false"))
        self.assertEqual((dynamic[0].get("number"), dynamic[1].get("variableName")), ("10", "enabled"))

    def test_activate_stage(self):
        stage = self.event.find("ActivateStage")
        self.assertEqual(stage.get("style"), "activate-stage")
        self.assertEqual(len(stage), 0)

    def test_rejects_unknown_input_and_property(self):
        for call in ('set_input("nope", 1)', 'set_target_heading("nope", 1)'):
            with self.subTest(call=call), self.assertRaises(CompileError):
                compile_source(f"@FlightStart\ndef main():\n    {call}\n")

    def test_new_control_names_emit_the_same_xml_as_original_names(self):
        pairs = (
            ('Set.Input("throttle", Input.Throttle)', 'set_input("throttle", game.throttle)'),
            ('Set.Target("Drone Ship")', 'set_target("Drone Ship")'),
            ('Set.TargetHeading("heading", 90)', 'set_target_heading("heading", 90)'),
            ('Set.NavSphere("Prograde")', 'lock_nav_sphere("Prograde")'),
            ('Set.NavVector(vec(1, 0, 0))', 'lock_nav_sphere("Vector", game.vector(1, 0, 0))'),
            ('Set.ActivateGroup(8)', 'activate_group(8)'),
            ('Set.ActivateGroup(8, False)', 'activate_group(8, False)'),
            ('Set.TimeMode("Normal")', 'set_time_mode("Normal")'),
            ('ActivateStage()', 'activate_stage()'),
        )
        template = "@FlightStart\ndef main():\n    {}\n"
        for direct, legacy in pairs:
            with self.subTest(direct=direct):
                self.assertEqual(compile_source(template.format(direct)).to_xml(),
                                 compile_source(template.format(legacy)).to_xml())


if __name__ == "__main__":
    unittest.main()
