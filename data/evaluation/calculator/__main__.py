"""Command-line entry point for the calculator."""

import argparse
import json
from pathlib import Path

from . import InputError, actions, all, link_check, load_snapshot, ratings, scenario, states, treatments


_COMMANDS = {fn.__name__: fn for fn in (states, scenario, ratings, actions, treatments, all, link_check)}


def _invalid_constant(value):
    raise InputError(f"malformed JSON: invalid value {value!r}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m calculator")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in _COMMANDS:
        subparser = subparsers.add_parser(command)
        subparser.add_argument("--risk-export", required=True, type=Path)
        subparser.add_argument("--rule-export", required=True, type=Path)
        if command != "link_check":
            subparser.add_argument("--input", required=True, type=Path)
        subparser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        data = None
        if args.command != "link_check":
            data = json.loads(args.input.read_text(encoding="utf-8"), parse_constant=_invalid_constant)
        snapshot = load_snapshot(args.risk_export, args.rule_export)
        result = _COMMANDS[args.command](data, snapshot)
        output = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2)
        args.output.write_text(output + "\n", encoding="utf-8", newline="\n")
    except json.JSONDecodeError as error:
        value = repr(error.doc[error.pos:error.pos + 24]) if error.pos < len(error.doc) else "end of input"
        parser.error(f"malformed JSON near {value}: {error}")
    except (InputError, OSError, UnicodeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
