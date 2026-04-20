from __future__ import annotations

import argparse
import sys

from prettytable import PrettyTable, TableStyle
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

VALID_FORMATS = ("text", "html", "json", "csv", "latex", "mediawiki", "rst")


def _load_csv_data(filepath: str) -> PrettyTable:
    """Load table data from a CSV file.

    Arguments:
        filepath: path to CSV file, or "-" for stdin
    """
    import csv

    if filepath == "-":
        reader = csv.reader(sys.stdin)
    else:
        fp = open(filepath, newline="")  # noqa: SIM115
        reader = csv.reader(fp)

    table = PrettyTable()
    header = next(reader, None)
    if header is None:
        return table
    table.field_names = header
    for row in reader:
        table.add_row(row)

    if filepath != "-":
        fp.close()

    return table


def _load_json_data(filepath: str) -> PrettyTable:
    """Load table data from a JSON file.

    The JSON should be an array of objects with consistent keys.

    Arguments:
        filepath: path to JSON file, or "-" for stdin
    """
    import json

    if filepath == "-":
        data = json.load(sys.stdin)
    else:
        with open(filepath) as fp:
            data = json.load(fp)

    table = PrettyTable()
    if not data or not isinstance(data, list):
        return table

    if isinstance(data[0], dict):
        table.field_names = list(data[0].keys())
        for obj in data:
            table.add_row([obj.get(f) for f in table.field_names])
    elif isinstance(data[0], list):
        table.field_names = [str(h) for h in data[0]]
        for row in data[1:]:
            table.add_row(row)

    return table


def _create_demo_table() -> PrettyTable:
    """Create the built-in demo table with Australian city data."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def _build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the prettytable CLI."""
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="Display tabular data in formatted ASCII tables.",
    )
    parser.add_argument(
        "--csv",
        metavar="FILE",
        help='read data from a CSV file (use "-" for stdin)',
    )
    parser.add_argument(
        "--json",
        metavar="FILE",
        help='read data from a JSON file (use "-" for stdin)',
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=VALID_FORMATS,
        default="text",
        dest="out_format",
        help="output format (default: text)",
    )
    parser.add_argument(
        "--style",
        "-s",
        help="table style name (e.g., default, markdown, rst, single_border)",
    )
    parser.add_argument(
        "--title",
        "-t",
        help="table title",
    )
    parser.add_argument(
        "--sort-by",
        help="field name to sort by",
    )
    parser.add_argument(
        "--sort-desc",
        action="store_true",
        help="sort in descending order",
    )
    parser.add_argument(
        "--fields",
        nargs="+",
        help="fields to include in output",
    )
    parser.add_argument(
        "--align",
        choices=["l", "c", "r"],
        help="set alignment for all columns",
    )
    parser.add_argument(
        "--auto-align",
        action="store_true",
        help="automatically align columns based on data type",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        help="hide the header row",
    )
    parser.add_argument(
        "--no-border",
        action="store_true",
        help="hide the table border",
    )
    parser.add_argument(
        "--output",
        "-o",
        metavar="FILE",
        help="write output to a file instead of stdout",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="show demo output with all styles and themes",
    )
    return parser


def _run_demo() -> None:
    """Run the built-in demo showing all styles and themes."""
    table = _create_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def main(argv: list[str] | None = None) -> None:
    """Main entry point for the prettytable CLI.

    Arguments:
        argv: command-line arguments (defaults to sys.argv[1:])
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.demo:
        _run_demo()
        return

    # Load data
    if args.csv:
        table = _load_csv_data(args.csv)
    elif args.json:
        table = _load_json_data(args.json)
    else:
        table = _create_demo_table()

    # Apply style
    if args.style:
        style = PrettyTable.style_from_name(args.style)
        table.set_style(style)

    # Apply options
    if args.title:
        table.title = args.title

    if args.sort_by:
        table.sortby = args.sort_by
        table.reversesort = args.sort_desc

    if args.fields:
        table.fields = args.fields

    if args.align:
        table.align = args.align

    if args.auto_align:
        table.auto_align()

    if args.no_header:
        table.header = False

    if args.no_border:
        table.border = False

    # Generate output
    output = table.get_formatted_string(args.out_format)

    # Write output
    if args.output:
        with open(args.output, "w") as fp:
            fp.write(output)
            fp.write("\n")
    else:
        print(output)


if __name__ == "__main__":
    main()
