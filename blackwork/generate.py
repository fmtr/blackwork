import os

from corio import sets
from corio.path import Path
from pydantic import Field
from pyrage import x25519


class Generate(sets.SubCommand):
    """

    Generate a private age X25519 identity. Capture stdout or use --output.

    """

    output: Path | None = Field(default=None, description='Create a new private identity file instead of writing to stdout.')

    def run(self) -> None:
        """

        Write a new identity to stdout or create it at the output path.

        """
        identity = x25519.Identity.generate()
        if self.output is None:
            print(identity)
            return

        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        descriptor = os.open(self.output, flags, 0o600)
        with os.fdopen(descriptor, 'w', encoding='ascii') as stream:
            print(identity, file=stream)
