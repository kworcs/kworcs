class DataManagerError(Exception):
    """Base class for DataManager errors."""
    pass

class ValidationError(DataManagerError):
    """Raised when input validation fails."""
    pass
