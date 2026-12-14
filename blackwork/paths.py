from enum import StrEnum

from corio import PackagePaths


class Suffix(StrEnum):
    RED = '.red.yml'
    BLACK = '.black.yml'


class BlackworkPaths(PackagePaths):
    """

    Locate Blackwork's package metadata and settings.

    """


paths = BlackworkPaths()
