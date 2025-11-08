"""SSH connection management."""

from pathlib import Path
from typing import Optional

import paramiko


class SSHConnection:
    """Manage SSH connections for remote operations."""

    def __init__(
        self,
        host: str,
        username: str,
        key_path: Path,
        port: int = 22,
    ):
        """Initialize SSH connection parameters.

        Args:
            host: Remote host address
            username: SSH username
            key_path: Path to SSH private key
            port: SSH port (default: 22)
        """
        self.host = host
        self.username = username
        self.key_path = key_path
        self.port = port
        self.client: Optional[paramiko.SSHClient] = None
        self.sftp: Optional[paramiko.SFTPClient] = None

    def connect(self) -> None:
        """Establish SSH connection."""
        try:
            # Create SSH client
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            # Load private key
            private_key = paramiko.RSAKey.from_private_key_file(str(self.key_path))

            # Connect
            self.client.connect(
                hostname=self.host,
                port=self.port,
                username=self.username,
                pkey=private_key,
                timeout=10,
            )

            # Create SFTP client
            self.sftp = self.client.open_sftp()

        except Exception as e:
            self.disconnect()
            raise ConnectionError(f"Failed to connect to {self.host}: {e}")

    def disconnect(self) -> None:
        """Close SSH connection."""
        if self.sftp:
            self.sftp.close()
            self.sftp = None

        if self.client:
            self.client.close()
            self.client = None

    def is_connected(self) -> bool:
        """Check if connection is active.

        Returns:
            True if connected, False otherwise
        """
        return self.client is not None and self.client.get_transport() is not None and self.client.get_transport().is_active()

    def __enter__(self) -> "SSHConnection":
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.disconnect()