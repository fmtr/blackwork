from __future__ import annotations

import os
import stat
from functools import cached_property
from typing import TYPE_CHECKING

from corio import sets
from corio.encrypt import EncryptorValues
from corio.logs import logger
from corio.path import Path
from pydantic import Field, PrivateAttr

from blackwork.paths import Suffix

if TYPE_CHECKING:
    from blackwork.cli import Cli


class Decrypt(sets.SubCommand):
    """

    Mirror encrypted files into a plaintext target tree.

    """

    source: Path = Field(default_factory=Path.cwd)
    target: Path = Field(default_factory=Path.cwd)
    restore: bool = False
    force: bool = False
    preserve: bool = False

    _config: Cli = PrivateAttr()

    @cached_property
    def encryptor(self) -> EncryptorValues:
        """

        Build the value-encrypting decryptor for the configured identity.

        """
        return EncryptorValues(key=self._config.identity.get_secret_value())

    async def run(self) -> None:
        """

        Decrypt every black file under the source tree.

        """
        with logger.span(f'Decrypting secrets from "{self.source}" to "{self.target}"...'):
            for path in self.source.glob(f'**/*{Suffix.BLACK}'):
                if path.is_file():
                    self.process_file(path)

    def target_path(self, path_black: Path) -> Path:
        """

        Map a black path to its red or plaintext target in the mirror tree.

        """
        relative = path_black.relative_to(self.source)
        raw = relative.name.removesuffix(Suffix.BLACK)
        name = raw if self.restore else f'{raw}{Suffix.RED}'
        return self.target / relative.parent / name

    def process_file(self, path_black: Path) -> Path | None:
        """

        Decrypt one file, skipping it when the target is newer or identical.

        """
        black = path_black.read_data()
        red = self.encryptor.decrypt(black)
        path_red = self.target_path(path_black)
        path_red.parent.mkdirf()

        if path_red.exists() and not self.force:
            if path_black.modified < path_red.modified:
                logger.info(f'Skipping {path_black}, as it is older than {path_red}')
                return None
            if red == path_red.read_data():
                logger.info(f'No change: {path_red}')
                self.preserve_red(path_red, path_black)
                return None

        logger.info(f'Writing new red: {path_red}')
        path_red.write_data(red)
        self.preserve_red(path_red, path_black)
        return path_red

    def preserve_red(self, path_red: Path, path_black: Path) -> None:
        """

        Copy the black file's permissions and ownership onto the red file.

        """
        if not self.preserve:
            return
        metadata = path_black.stat()
        path_red.chmod(stat.S_IMODE(metadata.st_mode))
        os.chown(path_red, metadata.st_uid, metadata.st_gid)
