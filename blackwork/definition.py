from __future__ import annotations

from functools import cached_property
from typing import Annotated, TYPE_CHECKING

from corio import dm
from corio.encrypt import EncryptorValuesSelect, Node
from corio.iterator import flatten_tree
from pydantic import BeforeValidator, Field, PrivateAttr

if TYPE_CHECKING:
    from blackwork.cli import Cli
    from corio.encrypt import Serializable

    type NodeFields = dict[str, str | bool | None]


def expand_glob(value: str | Node | NodeFields) -> Node | NodeFields:
    """

    Expand a shorthand path before Pydantic validates each node.

    """
    if isinstance(value, str):
        return Node(glob=value)
    return value


class Definition(dm.Base):
    """

    Select values to encrypt in files matching repository-relative globs.

    """

    _config: Cli = PrivateAttr()
    files: list[str]
    nodes: list[Annotated[Node, BeforeValidator(expand_glob)]] = Field(default_factory=list)

    @cached_property
    def encryptor(self) -> EncryptorValuesSelect:
        """

        Build the value-selecting encryptor for this definition.

        """
        key = self._config.identity.get_secret_value()
        return EncryptorValuesSelect(key=key, nodes=self.nodes)

    def is_keys_values_aligned(self, black: Serializable) -> bool:
        """

        Reuse ciphertext only if the same paths still require encryption.

        """
        for path, value in flatten_tree(black).items():
            selected = bool(self.encryptor.include(path))
            if selected != self.encryptor.is_encrypted(value):
                return False
        return True
