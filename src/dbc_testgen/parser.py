"""Deterministic DBC parsing, independent of language model processing."""

from pathlib import Path

import cantools
from cantools.database.errors import Error as CantoolsError

from .models import ParsedMessage, ParsedSignal


class DbcParseError(ValueError):
    """Raised when a DBC file cannot be loaded or converted."""


def parse_dbc(path: str | Path) -> tuple[ParsedMessage, ...]:
    """Load a DBC file and return its messages and signal definitions."""
    dbc_path = Path(path)
    try:
        database = cantools.database.load_file(dbc_path)
        messages = tuple(
            ParsedMessage(
                name=message.name,
                frame_id=message.frame_id,
                length=message.length,
                signals=tuple(
                    ParsedSignal(
                        name=signal.name,
                        start_bit=signal.start,
                        length=signal.length,
                        is_signed=signal.is_signed,
                        raw_minimum=(
                            -(1 << (signal.length - 1)) if signal.is_signed else 0
                        ),
                        raw_maximum=(
                            (1 << (signal.length - 1)) - 1
                            if signal.is_signed
                            else (1 << signal.length) - 1
                        ),
                        scale=signal.scale,
                        offset=signal.offset,
                        physical_minimum=signal.minimum,
                        physical_maximum=signal.maximum,
                        unit=signal.unit or None,
                        raw_choices=(
                            {int(value): str(label) for value, label in signal.choices.items()}
                            if signal.choices
                            else None
                        ),
                    )
                    for signal in message.signals
                ),
            )
            for message in database.messages
        )
    except (OSError, CantoolsError, TypeError, ValueError) as exc:
        raise DbcParseError(f"Could not parse DBC file '{dbc_path}': {exc}") from exc
    return messages
