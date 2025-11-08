"""Transfer mode enumeration."""

from enum import Enum, auto


class TransferMode(Enum):
    """Enumeration for transfer modes."""

    LOCAL = auto()  # Local file system to local file system
    REMOTE = auto()  # Local to/from remote via SSH/SCP

    @property
    def is_local(self) -> bool:
        """Check if mode is local."""
        return self == TransferMode.LOCAL

    @property
    def is_remote(self) -> bool:
        """Check if mode is remote."""
        return self == TransferMode.REMOTE