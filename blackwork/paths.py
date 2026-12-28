from enum import StrEnum

from corio import PackagePaths


class Suffix(StrEnum):
    """

    File suffixes distinguishing plaintext (red) and encrypted (black) files.

    """

    RED = '.red.yml'
    BLACK = '.black.yml'


class BlackworkPaths(PackagePaths):
    """

    Locate package metadata and settings for `blackwork`.

    """


paths = BlackworkPaths()
