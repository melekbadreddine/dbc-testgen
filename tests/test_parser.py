from pathlib import Path

import pytest

from dbc_testgen import DbcParseError, parse_dbc


VALID_DBC = '''VERSION ""

NS_ :

BS_:

BU_: ECU

BO_ 256 ExampleMessage: 8 ECU
 SG_ SignedSignal : 0|8@1- (0.5,-2) [-66|61.5] "unit" ECU
 SG_ UnsignedSignal : 8|8@1+ (1,0) [0|255] "" ECU
VAL_ 256 UnsignedSignal 0 "Inactive" 1 "Active";
'''


def test_parse_dbc_extracts_signal_facts(tmp_path: Path) -> None:
    dbc_path = tmp_path / "example.dbc"
    dbc_path.write_text(VALID_DBC, encoding="utf-8")

    messages = parse_dbc(dbc_path)

    assert len(messages) == 1
    message = messages[0]
    assert (message.name, message.frame_id, message.length) == ("ExampleMessage", 256, 8)
    signed, unsigned = message.signals
    assert (signed.name, signed.length, signed.is_signed) == ("SignedSignal", 8, True)
    assert (signed.scale, signed.offset) == (0.5, -2)
    assert (signed.raw_minimum, signed.raw_maximum) == (-128, 127)
    assert (signed.physical_minimum, signed.physical_maximum) == (-66, 61.5)
    assert signed.unit == "unit"
    assert unsigned.is_signed is False
    assert (unsigned.raw_minimum, unsigned.raw_maximum) == (0, 255)
    assert (unsigned.physical_minimum, unsigned.physical_maximum) == (0, 255)
    assert unsigned.raw_choices == {0: "Inactive", 1: "Active"}
    assert unsigned.unit is None


def test_parse_dbc_keeps_unspecified_physical_limits_missing(tmp_path: Path) -> None:
    dbc_path = tmp_path / "without_limits.dbc"
    dbc_path.write_text(
        VALID_DBC.replace(" [-66|61.5]", "").replace(" [0|255]", ""),
        encoding="utf-8",
    )

    signals = parse_dbc(dbc_path)[0].signals

    assert all(
        signal.physical_minimum is None and signal.physical_maximum is None
        for signal in signals
    )
    assert signals[0].raw_minimum == -128
    assert signals[0].raw_maximum == 127


def test_parse_dbc_reports_invalid_file(tmp_path: Path) -> None:
    dbc_path = tmp_path / "invalid.dbc"
    dbc_path.write_text("not a DBC file", encoding="utf-8")

    with pytest.raises(DbcParseError, match="Could not parse DBC file"):
        parse_dbc(dbc_path)
