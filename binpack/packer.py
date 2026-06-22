from .enums import Endian
from .types import pack_value, type_size, len_prefix_size, _LEN_PREFIX_TYPE


class Packer:
    def __init__(self, endian: Endian = Endian.BIG):
        self._endian = endian
        self._buffer = bytearray()
        self._fields = []

    def _write(self, data: bytes, field_name: str, field_type: str):
        self._buffer.extend(data)
        self._fields.append((field_name, field_type, len(data)))

    def write_int(self, field_name: str, value: int, bits: int = 32, signed: bool = True):
        type_name = f"{'int' if signed else 'uint'}{bits}"
        if bits not in (8, 16, 32, 64):
            raise ValueError(f"Invalid bits: {bits}. Must be 8, 16, 32, or 64.")
        if not signed and value < 0:
            raise ValueError(f"Unsigned field '{field_name}' cannot be negative: {value}")
        data = pack_value(type_name, value, self._endian)
        self._write(data, field_name, type_name)

    def write_int8(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=8, signed=True)

    def write_uint8(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=8, signed=False)

    def write_int16(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=16, signed=True)

    def write_uint16(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=16, signed=False)

    def write_int32(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=32, signed=True)

    def write_uint32(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=32, signed=False)

    def write_int64(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=64, signed=True)

    def write_uint64(self, field_name: str, value: int):
        self.write_int(field_name, value, bits=64, signed=False)

    def write_float(self, field_name: str, value: float, bits: int = 64):
        if bits not in (32, 64):
            raise ValueError(f"Invalid bits: {bits}. Must be 32 or 64.")
        type_name = f"float{bits}"
        data = pack_value(type_name, value, self._endian)
        self._write(data, field_name, type_name)

    def write_float32(self, field_name: str, value: float):
        self.write_float(field_name, value, bits=32)

    def write_float64(self, field_name: str, value: float):
        self.write_float(field_name, value, bits=64)

    def write_string(self, field_name: str, value: str, encoding: str = "utf-8"):
        encoded = value.encode(encoding)
        length = len(encoded)
        len_data = pack_value(_LEN_PREFIX_TYPE, length, self._endian)
        self._write(len_data, f"{field_name}.len", _LEN_PREFIX_TYPE)
        self._write(encoded, field_name, "string")

    def write_bytes(self, field_name: str, value: bytes):
        length = len(value)
        len_data = pack_value(_LEN_PREFIX_TYPE, length, self._endian)
        self._write(len_data, f"{field_name}.len", _LEN_PREFIX_TYPE)
        self._write(value, field_name, "bytes")

    def get_bytes(self) -> bytes:
        return bytes(self._buffer)

    def size(self) -> int:
        return len(self._buffer)

    def field_count(self) -> int:
        return len(self._fields)

    def __len__(self) -> int:
        return len(self._buffer)
