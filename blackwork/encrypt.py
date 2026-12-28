from __future__ import annotations

from typing import TYPE_CHECKING

from corio import sets
from corio.encrypt import Node
from corio.iterator import dedupe
from corio.logs import logger
from corio.path import Path
from pydantic import PrivateAttr

from blackwork.definition import Definition
from blackwork.paths import Suffix

if TYPE_CHECKING:
    from blackwork.cli import Cli


class Encrypt(sets.SubCommand):
    """

    Encrypt selected values under the current directory.

    """

    delete: bool = True
    _config: Cli = PrivateAttr()

    async def run(self) -> None:
        """

        Encrypt every red file resolved from the definitions in scope.

        """
        scope = Path.cwd()
        with logger.span(f'Encrypting secrets under "{scope}"...'):
            for path, definition in self.sources(scope).items():
                definition._config = self._config
                self.process_file(path, definition)

    def sources(self, scope: Path) -> dict[Path, Definition]:
        """

        Later definitions override earlier matches. Protect all values in
        unconfigured red files, including scalars at the document root.

        """
        by_path = {}
        for definition in self._config.definitions:
            for path in self.get_paths(definition):
                if path.is_relative_to(scope):
                    by_path[path] = definition

        for path in scope.glob(f'**/*{Suffix.RED}'):
            if path in by_path or not path.is_file():
                continue
            logger.warning(f'File not covered, all fields encrypted: {path}')
            nodes = [Node(glob='*'), Node(glob='**/*'), Node(glob=None)]
            by_path[path] = Definition(files=[], nodes=nodes)
        return by_path

    def get_paths(self, definition: Definition) -> list[Path]:
        """

        Prefer a red source over the original file for each raw name.

        """
        repo = self._config.path_repo
        paths = []
        for pattern in definition.files:
            paths.extend(repo.glob(f'{pattern}{Suffix.RED}'))
            for path in repo.glob(pattern):
                if path.name.endswith((Suffix.RED, Suffix.BLACK)):
                    continue
                if not path.with_name(f'{path.name}{Suffix.RED}').is_file():
                    paths.append(path)
        return [path for path in dedupe(paths) if path.is_file()]

    def process_file(self, path_red: Path, definition: Definition) -> Path | None:
        """

        Verify the round trip before writing or removing the plaintext.

        """
        red = path_red.read_data()
        encryptor = definition.encryptor
        black = encryptor.encrypt(red)
        if red != encryptor.decrypt(black):
            raise ValueError(f'Round-robin mismatch: {path_red}')

        raw = path_red.name.removesuffix(Suffix.RED)
        path_black = path_red.with_name(f'{raw}{Suffix.BLACK}')
        unchanged = False
        if path_black.exists():
            existing = path_black.read_data()
            unchanged = encryptor.decrypt(existing) == red and definition.is_keys_values_aligned(existing)

        if unchanged:
            logger.info(f'No change: {path_black}')
        else:
            logger.info(f'Writing new black: {path_black}')
            path_black.write_yaml(black)

        if self.delete:
            path_red.unlink()
        return None if unchanged else path_black
