from enum import StrEnum
from functools import cached_property
from typing import ClassVar, Self

from corio import sets
from corio.path import Path
from pydantic import Field, PrivateAttr, SecretStr, model_validator
from pydantic_settings import CLI_SUPPRESS, CliSubCommand
from pyrage import IdentityError, x25519

from blackwork.decrypt import Decrypt
from blackwork.definition import Definition
from blackwork.encrypt import Encrypt
from blackwork.generate import Generate
from blackwork.paths import paths
from blackwork.public import Public


class Env(StrEnum):
    """

    Environment variables supplying the age identity.

    """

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
    public: CliSubCommand[Public]
    encrypt: CliSubCommand[Encrypt]
    decrypt: CliSubCommand[Decrypt]

    _identity: SecretStr = PrivateAttr()

    @property
    def identity(self) -> SecretStr:
        """

        The validated age identity for the active subcommand.

        """
        return self._identity

    @model_validator(mode='after')
    def validate_identity(self) -> Self:
        """

        Load and inject the identity when a subcommand needs it.

        """
        command = self.public or self.encrypt or self.decrypt
        if command is None:
            return self
        self._identity = self.load_identity()
        command._config = self
        return self

    def load_identity(self) -> SecretStr:
        """

        Resolve the age identity from the key or key-file environment variable.

        """
        if self.age_key is not None and self.age_key_file is not None:
            raise ValueError(f'Set only one of {Env.AGE_KEY} and {Env.AGE_KEY_FILE}')
        if self.age_key_file is not None:
            try:
                key = self.age_key_file.read_text().strip()
            except (OSError, UnicodeError):
                raise ValueError(f'Cannot read the identity specified by {Env.AGE_KEY_FILE}') from None
        elif self.age_key is not None:
            key = self.age_key.get_secret_value().strip()
        else:
            raise ValueError(f'Set {Env.AGE_KEY} or {Env.AGE_KEY_FILE}')
        if not key:
            raise ValueError('Empty age identity')
        try:
            x25519.Identity.from_str(key)
        except IdentityError:
            raise ValueError('Invalid age X25519 identity') from None
        return SecretStr(key)

    @classmethod
    def find_yaml_file(cls) -> Path | None:
        """

        Find the nearest secrets definition file above the working directory.

        """
        try:
            return Path.cwd().find_up(cls.FILENAME)
        except FileNotFoundError:
            return None

    @cached_property
    def path_repo(self) -> Path:
        """

        Repository root containing the secrets definition, else the working directory.

        """
        path = self.find_yaml_file()
        return path.parent if path else Path.cwd()
