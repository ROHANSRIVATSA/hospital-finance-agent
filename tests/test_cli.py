import pytest

from hcris_mcp import __version__
from hcris_mcp.cli import main


def test_version_flag_prints_package_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"hcris-mcp {__version__}"


def test_no_arguments_prints_help(capsys):
    assert main([]) == 0
    assert "usage: hcris-mcp" in capsys.readouterr().out
