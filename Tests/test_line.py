from io import StringIO

import pytest

from addin_import import import_addin_module


Line = import_addin_module("commands.postProcessor.line").Line


def test_parse_line_recognizes_decimal_gcode_and_r_parameter():
    match = Line._PARSE_LINE_RE.match("G92.4 A0 R0")

    assert match is not None
    assert match.group("G") == "92.4"
    assert match.group("A") == "0"
    assert match.group("R") == "0"


def test_parse_line_reports_missing_r_parameter():
    match = Line._PARSE_LINE_RE.match("G0 A0")

    assert match is not None
    assert match.group("G") == "0"
    assert match.group("A") == "0"
    assert match.group("R") is None


def test_body_expression_preserves_decimal_gcode():
    match = Line._BODY_RE.match("N10 G92.4 A0 R0\n")

    assert match is not None
    assert match.group("N") == "N10 "
    assert match.group("G") == "92.4"


def test_write_removes_leading_line_number():
    output = StringIO()

    Line.write(output, "N105 G1 X2.5\n")

    assert output.getvalue() == " G1 X2.5\n"


def test_remove_feed_does_not_remove_comment_text():
    line = "G1 X10 F250 (keep F999)"

    assert Line.remove_feed_from_line(line) == "G1 X10  (keep F999)"


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("G54\n", None),
        ("N20 G55\n", None),
        ("G54.1 P2\n", None),
        ("G90 G54 G0 X10 Y5\n", "G90 G0 X10 Y5\n"),
        ("G0G59X1\n", "G0X1\n"),
        ("G90 G56\n", "G90\n"),
        ("G54 (select WCS)\n", "(select WCS)\n"),
        ("(G54 stays in comments)\n", "(G54 stays in comments)\n"),
        ("G1 X54 Y-55\n", "G1 X54 Y-55\n"),
        ("G540 G5\n", "G540 G5\n"),
        ("G59.1\n", "G59.1\n"),
        ("\n", "\n"),
    ],
)
def test_strip_work_offset(line, expected):
    assert Line.strip_work_offset(line) == expected
