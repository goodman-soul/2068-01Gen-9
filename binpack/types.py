import struct
from .enums import Endian


_FORMAT_MAP = {
    "int8": "b",
    "uint8": "B",
    "int16": "h",
    "uint16": "H",
    "int32": "i",
    "uint32": "I",
    "int64": "q",
    "uint64": "Q",
    "float32": "f",
    "float64": "d",
}

_SIZE_MAP = {
    "int8": 1,
    "uint8": 1,
    "int16": 2,
    "uint16": 2,
    "int32": 4,
    "uint32": 4,
    "int64": 8,
    "uint64": 8,
    "float32": 4,
    "float64": 8,
}

_LEN_PREFIX_TYPE = "uint32"


def _endian_prefix(endian: Endian) -> str:
    return ">" if endian == Endian.BIG else "<"


def pack_value(type_name: str, value, endian: Endian) -> bytes:
    if type_name not in _FORMAT_MAP:
        raise ValueError(f"Unknown type: {type_name}")
    fmt = _endian_prefix(endian) + _FORMAT_MAP[type_name]
    return struct.pack(fmt, value)


def unpack_value(type_name: str, data: bytes, offset: int, endian: Endian):
    if type_name not in _FORMAT_MAP:
        raise ValueError(f"Unknown type: {type_name}")
    size = _SIZE_MAP[type_name]
    if offset + size > len(data):
        raise IndexError(
            f"Out of bounds: need {size} bytes at offset {offset}, "
            f"but only {len(data) - offset} bytes available"
        )
    fmt = _endian_prefix(endian) + _FORMAT_MAP[type_name]
    value = struct.unpack(fmt, data[offset : offset + size])[0]
    return value, offset + size


def type_size(type_name: str) -> int:
    if type_name not in _SIZE_MAP:
        raise ValueError(f"Unknown type: {type_name}")
    return _SIZE_MAP[type_name]


def len_prefix_size() -> int:
    return _SIZE_MAP[_LEN_PREFIX_TYPE]
