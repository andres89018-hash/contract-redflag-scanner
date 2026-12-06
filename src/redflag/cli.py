"""Command-line interface for contract-redflag-scanner."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import List, Optional

from redflag import __version__
from redflag.prompt_builder import build_audit_prompt
from redflag.scanner import format_scan_report, scan_contract


def _read_contract_file(file_path: str) -> tuple[str, str]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo del contrato: {file_path}")
    if not path.is_file():
        raise IsADirectoryError(f"La ruta no es un archivo válido: {file_path}")
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        raise ValueError(f"El archivo del contrato está vacío: {file_path}")
    return path.name, content


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="redflag",
        description="Escáner offline de banderas rojas en contratos freelance/pyme (ES/EN).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser(
        "scan",
        help="Escanea un contrato (.txt o .md) y calcula su risk_score (0-100).",
    )
    scan_parser.add_argument("file", help="Ruta al archivo del contrato (.txt o .md).")
    scan_parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime el resultado del escaneo en JSON.",
    )
    scan_parser.add_argument(
        "--fail-above",
        type=int,
        default=None,
        metavar="SCORE",
        help="Devuelve código de salida 2 si risk_score es mayor que SCORE.",
    )

    prompt_parser = subparsers.add_parser(
        "prompt",
        help="Genera un prompt auditor para revisión profunda del contrato en cualquier LLM.",
    )
    prompt_parser.add_argument("file", help="Ruta al archivo del contrato (.txt o .md).")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        source_name, content = _read_contract_file(args.file)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    result = scan_contract(content, source_name=source_name)

    if args.command == "scan":
        if args.json:
            print(result.to_json())
        else:
            print(format_scan_report(result), end="")

        if args.fail_above is not None and result.risk_score > args.fail_above:
            return 2
        return 0

    if args.command == "prompt":
        print(build_audit_prompt(content, result), end="")
        return 0

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
