import sys

import pytest
from corio.path import Path
from pyrage import x25519

from blackwork.cli import Env
from blackwork.entrypoint import main


@pytest.mark.parametrize('use_file', [True, False])
def test_cli_round_trip(tmp_path, monkeypatch, capsys, use_file):
    repo = Path(tmp_path)
    monkeypatch.chdir(repo)
    monkeypatch.setattr(sys, 'argv', ['blackwork', 'generate'])
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code is None
    captured = capsys.readouterr()
    identity = x25519.Identity.from_str(captured.out.rstrip('\n'))
    assert captured.out == f'{identity}\n'
    assert str(identity) not in captured.err
    if use_file:
        path = repo / 'identity.key'
        path.write_text(captured.out)
        monkeypatch.setenv(Env.AGE_KEY_FILE, str(path))
    else:
        monkeypatch.setenv(Env.AGE_KEY, str(identity))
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
