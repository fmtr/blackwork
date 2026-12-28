from __future__ import annotations

from typing import TYPE_CHECKING

from corio import sets
from corio.encrypt import Encryptor
from pydantic import PrivateAttr

if TYPE_CHECKING:
    from blackwork.cli import Cli


class Public(sets.SubCommand):
    """

    Print the public age recipient for the configured identity.

    """

    _config: Cli = PrivateAttr()

    def run(self) -> None:
        """

        Print the public age recipient for the configured identity.

        """
        key = self._config.identity.get_secret_value()
        print(Encryptor(key=key).public_key)
