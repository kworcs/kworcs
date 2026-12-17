class DtoMixin:
    def validate_int_fields(self, *fields):
        for field in fields:
            value = getattr(self, field)
            if value is not None and not isinstance(value, int):
                raise TypeError(
                    f"{self.__class__.__name__}.{field} must be int, got {type(value).__name__}"
                )

    @classmethod
    def _required_int(cls, row, field): return int(row[field])
    @classmethod
    def _required_str(cls, row, field): return str(row[field])
    @classmethod
    def _optional_int(cls, row, field):
        value = row[field]
        return None if value is None else int(value)
    @classmethod
    def _optional_str(cls, row, field):
        value = row[field]
        return None if value is None else str(value)