from .enums import Endian
from .types import unpack_value, type_size, len_prefix_size, _LEN_PREFIX_TYPE


class UnpackError(Exception):
    def __init__(self, message: str, field_name: str = None, offset: int = None, field_type: str = None):
        self.field_name = field_name
        self.offset = offset
        self.field_type = field_type
        parts = []
        if field_name is not None:
            parts.append(f"field '{field_name}'")
        if field_type is not None:
            parts.append(f"type {field_type}")
        if offset is not None:
            parts.append(f"at offset {offset}")
        if parts:
            message = f"{message} ({', '.join(parts)})"
        super().__init__(message)


class Unpacker:
    def __init__(self, data: bytes, endian: Endian = Endian.BIG):
        self._data = data
        self._endian = endian
        self._offset = 0
        self._fields = []
        self._field_index = 0

    def _read(self, field_name: str, field_type: str, size: int) -> bytes:
        if self._offset + size > len(self._data):
            remaining = len(self._data) - self._offset
            raise UnpackError(
                f"Out of bounds: need {size} bytes but only {remaining} bytes remaining",
                field_name=field_name,
                offset=self._offset,
                field_type=field_type,
            )
        result = self._data[self._offset : self._offset + size]
        self._fields.append((field_name, field_type, self._offset, size))
        self._offset += size
        self._field_index += 1
        return result

    def read_int(self, field_name: str, bits: int = 32, signed: bool = True) -> int:
        if bits not in (8, 16, 32, 64):
            raise ValueError(f"Invalid bits: {bits}. Must be 8, 16, 32, or 64.")
        type_name = f"{'int' if signed else 'uint'}{bits}"
        size = type_size(type_name)
        try:
            self._read(field_name, type_name, size)
            value, _ = unpack_value(type_name, self._data, self._offset - size, self._endian)
            return value
        except UnpackError:
            raise
        except Exception as e:
            raise UnpackError(
                str(e),
                field_name=field_name,
                offset=self._offset,
                field_type=type_name,
            ) from e

    def read_int8(self, field_name: str) -> int:
        return self.read_int(field_name, bits=8, signed=True)

    def read_uint8(self, field_name: str) -> int:
        return self.read_int(field_name, bits=8, signed=False)

    def read_int16(self, field_name: str) -> int:
        return self.read_int(field_name, bits=16, signed=True)

    def read_uint16(self, field_name: str) -> int:
        return self.read_int(field_name, bits=16, signed=False)

    def read_int32(self, field_name: str) -> int:
        return self.read_int(field_name, bits=32, signed=True)

    def read_uint32(self, field_name: str) -> int:
        return self.read_int(field_name, bits=32, signed=False)

    def read_int64(self, field_name: str) -> int:
        return self.read_int(field_name, bits=64, signed=True)

    def read_uint64(self, field_name: str) -> int:
        return self.read_int(field_name, bits=64, signed=False)

    def read_float(self, field_name: str, bits: int = 64) -> float:
        if bits not in (32, 64):
            raise ValueError(f"Invalid bits: {bits}. Must be 32 or 64.")
        type_name = f"float{bits}"
        size = type_size(type_name)
        try:
            self._read(field_name, type_name, size)
            value, _ = unpack_value(type_name, self._data, self._offset - size, self._endian)
            return value
        except UnpackError:
            raise
        except Exception as e:
            raise UnpackError(
                str(e),
                field_name=field_name,
                offset=self._offset,
                field_type=type_name,
            ) from e

    def read_float32(self, field_name: str) -> float:
        return self.read_float(field_name, bits=32)

    def read_float64(self, field_name: str) -> float:
        return self.read_float(field_name, bits=64)

    def read_string(self, field_name: str, encoding: str = "utf-8") -> str:
        try:
            length = self.read_int(f"{field_name}.len", bits=32, signed=False)
            if length < 0:
                raise UnpackError(
                    f"Negative string length: {length}",
                    field_name=field_name,
                    offset=self._offset - len_prefix_size(),
                    field_type="string",
                )
            raw = self._read(field_name, "string", length)
            return raw.decode(encoding)
        except UnpackError:
            raise
        except UnicodeDecodeError as e:
            raise UnpackError(
                f"String decode error: {e}",
                field_name=field_name,
                offset=self._offset - length,
                field_type="string",
            ) from e

    def read_bytes(self, field_name: str) -> bytes:
        try:
            length = self.read_int(f"{field_name}.len", bits=32, signed=False)
            if length < 0:
                raise UnpackError(
                    f"Negative bytes length: {length}",
                    field_name=field_name,
                    offset=self._offset - len_prefix_size(),
                    field_type="bytes",
                )
            return self._read(field_name, "bytes", length)
        except UnpackError:
            raise
        except Exception as e:
            raise UnpackError(
                str(e),
                field_name=field_name,
                offset=self._offset,
                field_type="bytes",
            ) from e

    def offset(self) -> int:
        return self._offset

    def remaining(self) -> int:
        return len(self._data) - self._offset

    def has_more(self) -> bool:
        return self.remaining() > 0

    def size(self) -> int:
        return len(self._data)

    def field_count(self) -> int:
        return len(self._fields)

    def get_field_info(self, index: int):
        return self._fields[index]

    def __len__(self) -> int:
        return len(self._data)
