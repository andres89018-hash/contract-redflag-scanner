"""Unit tests for contract-redflag-scanner."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import unittest

from redflag.cli import main
from redflag.prompt_builder import build_audit_prompt
from redflag.scanner import LEGAL_DISCLAIMER, format_scan_report, scan_contract


REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_CONTRACT = REPO_ROOT / "examples" / "contrato-freelance-trampa.md"


class ScannerTests(unittest.TestCase):
    def test_detects_all_six_red_flags_in_example_contract(self) -> None:
        text = EXAMPLE_CONTRACT.read_text(encoding="utf-8")
        result = scan_contract(text, source_name="contrato-freelance-trampa.md")

        self.assertEqual(result.keyword, "CONTRATO")
        self.assertEqual(result.risk_score, 100)
        self.assertEqual(result.risk_level, "ALTO")
        codes = {f.code for f in result.flags_detected}
        self.assertEqual(
            codes,
            {
                "auto_renewal",
                "ip_assignment_unpaid",
                "abusive_non_compete",
                "long_or_undefined_payment",
                "unlimited_liability",
                "unilateral_termination",
            },
        )
        report = format_scan_report(result)
        self.assertIn("AVISO LEGAL:", report)

    def test_detects_english_red_flags(self) -> None:
        english_contract = (
            "This agreement will automatically renew each year.\n"
            "Contractor assigns all intellectual property upon creation regardless of payment.\n"
            "Contractor agrees to a 24-month non-compete clause.\n"
            "Client pays on Net 90 terms.\n"
            "Contractor accepts unlimited liability.\n"
            "Client may terminate at any time without notice and without payment.\n"
        )
        result = scan_contract(english_contract, source_name="msa.txt")
        self.assertEqual(len(result.flags_detected), 6)
        self.assertEqual(result.risk_score, 100)

    def test_clean_contract_scores_zero(self) -> None:
        clean = (
            "Servicios de diseño web. Pago 50% al inicio y 50% contra entrega (Net 15).\n"
            "La propiedad intelectual se transfiere únicamente al recibir el pago completo.\n"
            "Cualquiera de las partes puede terminar con 15 días de preaviso pagando lo ejecutado.\n"
        )
        result = scan_contract(clean, source_name="limpio.txt")
        self.assertEqual(result.risk_score, 0)
        self.assertEqual(result.risk_level, "MÍNIMO")
        self.assertEqual(len(result.flags_detected), 0)


class PromptTests(unittest.TestCase):
    def test_prompt_contains_disclaimer_and_findings(self) -> None:
        text = EXAMPLE_CONTRACT.read_text(encoding="utf-8")
        scan = scan_contract(text, source_name="contrato-freelance-trampa.md")
        prompt = build_audit_prompt(text, scan)

        self.assertIn(LEGAL_DISCLAIMER, prompt)
        self.assertIn("CONTRATO", prompt)
        self.assertIn("unlimited_liability", prompt)


class CliTests(unittest.TestCase):
    def test_cli_scan_json(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["scan", str(EXAMPLE_CONTRACT), "--json"])

        self.assertEqual(code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["risk_score"], 100)
        self.assertEqual(payload["flags_count"], 6)
        self.assertIn("AVISO LEGAL:", payload["disclaimer"])

    def test_cli_fail_above_returns_2(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["scan", str(EXAMPLE_CONTRACT), "--fail-above", "50"])

        self.assertEqual(code, 2)
        self.assertIn("Risk Score: 100/100", stdout.getvalue())

    def test_cli_prompt(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["prompt", str(EXAMPLE_CONTRACT)])

        self.assertEqual(code, 0)
        self.assertIn("INSTRUCCIONES DE AUDITORÍA", stdout.getvalue())

    def test_cli_missing_file_returns_1(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["scan", "no-existe-contrato.md"])

        self.assertEqual(code, 1)
        self.assertIn("Error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
