"""Validated representations of facts extracted from DBC files."""

from pydantic import BaseModel, ConfigDict


class ParsedSignal(BaseModel):
    """DBC-derived definition of one CAN signal."""

    model_config = ConfigDict(frozen=True)

    name: str
    start_bit: int
    length: int
    is_signed: bool
    scale: float
    offset: float
    minimum: float | None = None
    maximum: float | None = None
    unit: str | None = None
    choices: dict[int, str] | None = None


class ParsedMessage(BaseModel):
    """DBC-derived definition of one CAN message and its signals."""

    model_config = ConfigDict(frozen=True)

    name: str
    frame_id: int
    length: int
    signals: tuple[ParsedSignal, ...]
