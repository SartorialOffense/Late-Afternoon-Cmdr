"""Command-line interface for LateAfterCommander."""

from pathlib import Path
from typing import Optional

import click

from .models import TransferMode


class Config:
    """Configuration for the application."""

    def __init__(
        self,
        test_mode: bool = False,
        source: Optional[Path] = None,
        destination: Optional[Path] = None,
        key_path: Optional[Path] = None,
        user: Optional[str] = None,
        host: Optional[str] = None,
        port: int = 22,
    ):
        self.test_mode = test_mode
        self.source = source or Path.cwd()
        self.destination = destination or Path.cwd()
        self.key_path = key_path
        self.user = user
        self.host = host
        self.port = port

    @property
    def mode(self) -> TransferMode:
        """Get the transfer mode."""
        return TransferMode.LOCAL if self.test_mode else TransferMode.REMOTE

    def validate(self) -> None:
        """Validate the configuration."""
        if self.test_mode:
            # Test mode validation
            if not self.source:
                raise click.ClickException("Source path is required in test mode")
            if not self.destination:
                raise click.ClickException("Destination path is required in test mode")
            if not self.source.exists():
                raise click.ClickException(f"Source path does not exist: {self.source}")
            if not self.destination.exists():
                raise click.ClickException(f"Destination path does not exist: {self.destination}")
        else:
            # Remote mode validation
            if not self.key_path:
                raise click.ClickException("SSH key path is required for remote mode")
            if not self.user:
                raise click.ClickException("Username is required for remote mode")
            if not self.host:
                raise click.ClickException("Host is required for remote mode")
            if not self.source:
                raise click.ClickException("Source path is required")
            if not self.destination:
                raise click.ClickException("Destination path is required")
            if self.key_path and not self.key_path.exists():
                raise click.ClickException(f"SSH key does not exist: {self.key_path}")


@click.command()
@click.option(
    "--test-mode",
    is_flag=True,
    help="Run in test mode using local filesystem for both source and destination",
)
@click.option(
    "--source",
    type=click.Path(exists=False, path_type=Path),
    help="Source directory path",
)
@click.option(
    "--destination",
    type=click.Path(exists=False, path_type=Path),
    help="Destination directory path",
)
@click.option(
    "--key",
    type=click.Path(exists=False, path_type=Path),
    help="SSH private key path (for remote mode)",
)
@click.option(
    "--user",
    type=str,
    help="SSH username (for remote mode)",
)
@click.option(
    "--host",
    type=str,
    help="SSH host (for remote mode)",
)
@click.option(
    "--port",
    type=int,
    default=22,
    help="SSH port (default: 22)",
)
@click.version_option(version="0.1.0", prog_name="LateAfterCommander")
def cli(
    test_mode: bool,
    source: Optional[Path],
    destination: Optional[Path],
    key: Optional[Path],
    user: Optional[str],
    host: Optional[str],
    port: int,
) -> Config:
    """
    🚀 LateAfterCommander - Rapid file transfer with dual-panel browser

    Examples:

    Test mode (local-to-local):
        lac --test-mode --source /tmp/source --destination /tmp/dest

    Remote mode (via SSH):
        lac --key ~/.ssh/id_rsa --user admin --host server.com \\
            --source /local/dir --destination /remote/dir
    """
    config = Config(
        test_mode=test_mode,
        source=source,
        destination=destination,
        key_path=key,
        user=user,
        host=host,
        port=port,
    )

    try:
        config.validate()
    except click.ClickException as e:
        click.echo(f"❌ Error: {e.message}", err=True)
        raise

    return config


def get_config() -> Config:
    """Get configuration from command-line arguments."""
    import sys

    # Parse arguments without running the click command
    ctx = cli.make_context("lac", sys.argv[1:])
    params = ctx.params

    return Config(
        test_mode=params["test_mode"],
        source=params["source"],
        destination=params["destination"],
        key_path=params["key"],
        user=params["user"],
        host=params["host"],
        port=params["port"],
    )