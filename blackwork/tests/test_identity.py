import sys

import pytest
from pydantic import ValidationError
from pyrage import x25519

from blackwork.cli import Cli, Env
from blackwork.entrypoint import main


@pytest.mark.parametrize('source', ['malformed', 'missing_file', 'conflict'])
def test_cli_rejects_invalid_identity(source, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, 'argv', ['blackwork', 'public'])
    secret = 'not-a-private-identity'
    if source != 'missing_file':
        monkeypatch.setenv(Env.AGE_KEY, secret)
    if source != 'malformed':
        monkeypatch.setenv(Env.AGE_KEY_FILE, str(tmp_path / 'absent'))
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert secret not in captured.err


@pytest.mark.parametrize('source', ['missing', 'both', 'empty', 'blank_file'])
def test_invalid_identity_keeps_input(source, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv('FMTR_AGE_KEY', str(x25519.Identity.generate()))
    if source in ('both', 'empty'):
        key = str(x25519.Identity.generate()) if source == 'both' else ''
        monkeypatch.setenv(Env.AGE_KEY, key)
    if source in ('both', 'blank_file'):
        path = tmp_path / 'identity.key'
        path.write_text(str(x25519.Identity.generate()) if source == 'both' else '\n')
        monkeypatch.setenv(Env.AGE_KEY_FILE, str(path))
    red = tmp_path / 'sample.red.yml'
    red.write_text('example')
    with pytest.raises(ValidationError):
        Cli(_cli_parse_args=['encrypt'])
    assert red.read_text() == 'example'
    assert not (tmp_path / 'sample.black.yml').exists()


def test_identity_not_exposed_in_settings(monkeypatch):
    key = str(x25519.Identity.generate())
    monkeypatch.setenv(Env.AGE_KEY, key)
    cli = Cli(_cli_parse_args=['decrypt'])
    assert cli.identity.get_secret_value() == key
    assert key not in repr(cli)
    assert key not in cli.model_dump_json()
