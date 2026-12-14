import stat
import sys

import pytest
from pyrage import x25519

from blackwork.entrypoint import main


def test_generate_private_files(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    identities = set()
    for name in ['first.key', 'second.key']:
        monkeypatch.setattr(sys, 'argv', ['blackwork', 'generate', '--output', name])
        with pytest.raises(SystemExit) as result:
            main()
        assert result.value.code is None
        path = tmp_path / name
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        identity = x25519.Identity.from_str(path.read_text().strip())
        captured = capsys.readouterr()
        assert not captured.out
        assert str(identity) not in captured.err
        identities.add(str(identity.to_public()))
    assert len(identities) == 2


@pytest.mark.parametrize('symlink', [False, True])
def test_generate_refuses_existing_output(tmp_path, monkeypatch, symlink):
    monkeypatch.chdir(tmp_path)
    original = tmp_path / 'original'
    original.write_text('unchanged')
    destination = original
    if symlink:
        destination = tmp_path / 'link'
        destination.symlink_to(original)
    monkeypatch.setattr(sys, 'argv', ['blackwork', 'generate', '--output', str(destination)])
    with pytest.raises(FileExistsError):
        main()
    assert original.read_text() == 'unchanged'
