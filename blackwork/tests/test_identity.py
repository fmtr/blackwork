import asyncio

import pytest
from pyrage import x25519

from blackwork.cli import Cli, Env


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
    cli = Cli(_cli_parse_args=['encrypt'])
    with pytest.raises(ValueError):
        asyncio.run(cli.encrypt.run())
    assert red.read_text() == 'example'
    assert not (tmp_path / 'sample.black.yml').exists()


def test_identity_not_exposed_in_settings(monkeypatch):
    key = str(x25519.Identity.generate())
    monkeypatch.setenv(Env.AGE_KEY, key)
    cli = Cli(_cli_parse_args=['decrypt'])
    assert cli.identity.get_secret_value() == key
    assert key not in repr(cli)
    assert key not in cli.model_dump_json()
