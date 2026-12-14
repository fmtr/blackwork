import sys

import pytest
from pyrage import x25519

from blackwork.cli import Env
from blackwork.entrypoint import main


@pytest.mark.parametrize('source', [Env.AGE_KEY, Env.AGE_KEY_FILE])
def test_public_prints_only_recipient(source, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    identity = x25519.Identity.generate()
    if source == Env.AGE_KEY_FILE:
        path = tmp_path / 'identity.key'
        path.write_text(f'{identity}\n')
        monkeypatch.setenv(source, str(path))
    else:
        monkeypatch.setenv(source, str(identity))
    monkeypatch.setattr(sys, 'argv', ['blackwork', 'public'])
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code is None
    captured = capsys.readouterr()
    assert captured.out == f'{identity.to_public()}\n'
    assert str(identity) not in captured.err


@pytest.mark.parametrize('command', ['public', 'encrypt', 'decrypt'])
def test_cli_requires_identity(command, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, 'argv', ['blackwork', command])
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert Env.AGE_KEY in captured.err
    assert Env.AGE_KEY_FILE in captured.err
