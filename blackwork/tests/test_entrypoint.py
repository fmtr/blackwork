import sys

import pytest
from corio.constants import Constants
from corio.path import Path
from pyrage import x25519

from blackwork.entrypoint import main


def test_cli_round_trip(tmp_path, monkeypatch):
    repo = Path(tmp_path)
    monkeypatch.chdir(repo)
    monkeypatch.setenv(Constants.FMTR_AGE_KEY_KEY, str(x25519.Identity.generate()))
    definition = {'files': ['app.yaml'], 'nodes': ['auth/token']}
    (repo / '.secrets.yml').write_yaml({'definitions': [definition]})
    red = repo / 'app.yaml.red.yml'
    data = {'auth': {'token': 'private-value'}, 'region': 'west'}
    red.write_yaml(data)

    monkeypatch.setattr(sys, 'argv', ['blackwork', 'encrypt'])
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code is None
    assert not red.exists()
    black = repo / 'app.yaml.black.yml'
    assert 'private-value' not in black.read_text()
    assert black.read_data()['region'] == 'west'

    monkeypatch.setattr(sys, 'argv', ['blackwork', 'decrypt'])
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code is None
    assert red.read_data() == data
