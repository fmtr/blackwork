from enum import StrEnum
from functools import cached_property
from typing import ClassVar

from corio import sets
from corio.path import Path
from pydantic import Field, SecretStr
from pydantic_settings import CLI_SUPPRESS, CliSubCommand

from blackwork.decrypt import Decrypt
from blackwork.definition import Definition
from blackwork.encrypt import Encrypt
from blackwork.generate import Generate
from blackwork.paths import paths


class Env(StrEnum):
    AGE_KEY = 'BLACKWORK_AGE_KEY'
    AGE_KEY_FILE = 'BLACKWORK_AGE_KEY_FILE'


class Cli(sets.Base):
    """

    Encrypt and restore repository secrets using .secrets.yml definitions.

    """

    paths = paths
    FILENAME: ClassVar[str] = '.secrets.yml'
    age_key: SecretStr | None = Field(
        default=None, validation_alias=Env.AGE_KEY, exclude=True, repr=False, description=CLI_SUPPRESS,
    )
    age_key_file: Path | None = Field(
        default=None, validation_alias=Env.AGE_KEY_FILE, description=CLI_SUPPRESS,
    )
    definitions: list[Definition] = Field(default_factory=list)
    generate: CliSubCommand[Generate]
    encrypt: CliSubCommand[Encrypt]
    decrypt: CliSubCommand[Decrypt]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        if self.encrypt:
            self.encrypt._config = self
        if self.decrypt:
            self.decrypt._config = self

    @cached_property
    def identity(self) -> SecretStr:
        if self.age_key is not None and self.age_key_file is not None:
            raise ValueError(f'Set only one of {Env.AGE_KEY} and {Env.AGE_KEY_FILE}')
        if self.age_key_file is not None:
            key = self.age_key_file.read_text().strip()
        elif self.age_key is not None:
            key = self.age_key.get_secret_value().strip()
        else:
            raise ValueError(f'Set {Env.AGE_KEY} or {Env.AGE_KEY_FILE}')
        if not key:
            raise ValueError('Empty age identity')
        return SecretStr(key)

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
