"""The `gda` command: `gda hello` and `gda ask`."""

import argparse

from dotenv import find_dotenv, load_dotenv

from governed_data_agent import ask, hello

COMMANDS = {
    "hello": (hello.run, "three streamed hello-world calls, timed and logged to logs/calls.csv"),
    "ask": (ask.run, "question -> SQL smoke test over the hand-set questions"),
}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="gda", description="Governed data agent.")
    subcommands = parser.add_subparsers(dest="command", required=True)
    for name, (_, help_text) in COMMANDS.items():
        subcommands.add_parser(name, help=help_text)
    args = parser.parse_args(argv)

    load_dotenv(find_dotenv(usecwd=True))  # .env in the current folder, if any; real env vars win
    run, _ = COMMANDS[args.command]
    run()
