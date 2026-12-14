from functools import cached_property
from typing import ClassVar

from corio import sets
from corio.path import Path
from pydantic import Field
from pydantic_settings import CliSubCommand

from blackwork.decrypt import Decrypt
from blackwork.definition import Definition
from blackwork.encrypt import Encrypt
from blackwork.paths import paths


class Cli(sets.Base):
    """

    Encrypt and restore repository secrets using .secrets.yml definitions.

    """

    paths = paths
    FILENAME: ClassVar[str] = '.secrets.yml'
    definitions: list[Definition] = Field(default_factory=list)
    encrypt: CliSubCommand[Encrypt]
    decrypt: CliSubCommand[Decrypt]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        if self.encrypt:
            self.encrypt._config = self

    @classmethod
    def find_yaml_file(cls) -> Path | None:
        try:
            return Path.cwd().find_up(cls.FILENAME)
        except FileNotFoundError:
            return None

    @cached_property
    def path_repo(self) -> Path:
        path = self.find_yaml_file()
        return path.parent if path else Path.cwd()
