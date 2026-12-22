"""The gda command: each subcommand reaches its run function."""

import pytest

from governed_data_agent import cli


def test_each_subcommand_calls_its_run(monkeypatch):
    called = []
    for name, (_, help_text) in list(cli.COMMANDS.items()):
        monkeypatch.setitem(cli.COMMANDS, name, (lambda n=name: called.append(n), help_text))
    cli.main(["hello"])
    cli.main(["ask"])
    assert called == ["hello", "ask"]


def test_no_subcommand_is_an_error():
    with pytest.raises(SystemExit):
        cli.main([])
