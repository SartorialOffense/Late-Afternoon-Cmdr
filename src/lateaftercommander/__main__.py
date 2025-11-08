"""Entry point for LateAfterCommander."""

import sys
from pathlib import Path

import click

from .app import LateAfterCommanderApp
from .cli import cli, Config


def main() -> None:
    """Main entry point."""
    try:
        # Parse CLI arguments
        config = cli.main(standalone_mode=False)

        if not isinstance(config, Config):
            # Click will handle the output (help, version, etc.)
            return

        # Run the application
        app = LateAfterCommanderApp(config)
        app.run()

    except click.ClickException as e:
        # CLI argument errors already formatted by click
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()