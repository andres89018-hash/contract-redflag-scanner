"""Offline bilingual (ES/EN) scanner for 6 critical freelance/SMB contract red flags."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import re
import unicodedata
from typing import List


LEGAL_DISCLAIMER = (
    "AVISO LEGAL: Este reporte es una orientación automatizada de carácter informativo y educativo. "
    "NO constituye ni reemplaza asesoría legal profesional. Consulta a un abogado antes de firmar."
)


def _strip_accents(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


def _normalize(text: str) -> str:
    return _strip_accents(text).lower()


@dataclass
class RedFlagMatch:
    code: str
    title: str
    severity: str
    weight: int
    evidence: List[str] = field(default_factory=list)
    recommendation: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ScanResult:
    source_name: str
    keyword: str
    risk_score: int
    risk_level: str
    flags_detected: List[RedFlagMatch] = field(default_factory=list)
    disclaimer: str = LEGAL_DISCLAIMER

    def to_dict(self) -> dict:
        return {
            "source_name": self.source_name,
            "keyword": self.keyword,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "flags_count": len(self.flags_detected),
            "flags_detected": [f.to_dict() for f in self.flags_detected],
            "disclaimer": self.disclaimer,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


_RULES = [
    {
        "code": "auto_renewal",
        "title": "Renovación automática oculta",
        "severity": "MEDIA",
        "weight": 14,
        "patterns": [
            re.compile(r"renov\w*\s+automatic\w*"),
            re.compile(r"prorrog\w*\s+automatic\w*"),
            re.compile(r"auto[-\s]?renew\w*"),
            re.compile(r"automatically\s+renew\w*"),
            re.compile(r"evergreen\s+clause"),
        ],
        "recommendation": (
            "Pide renovación solo por acuerdo expreso por escrito (opt-in) o reduce el preaviso a 15-30 días."
        ),
    },
    {
        "code": "ip_assignment_unpaid",
        "title": "Cesión total/irrevocable de IP sin pago previo",
        "severity": "ALTA",
        "weight": 18,
        "patterns": [
            re.compile(
                r"(?:cede|cesion|transfiere|transferencia)[^.\n]{0,120}(?:propiedad\s+intelectual|derechos|codigo\s+fuente)[^.\n]{0,120}(?:irrevocable|perpetu\w*|independencia\s+del\s+estado\s+de\s+pago|sin\s+pago|desde\s+el\s+momento\s+de\s+su\s+creacion)"
            ),
            re.compile(
                r"(?:irrevocabl\w*|perpetu\w*)[^.\n]{0,100}(?:propiedad\s+intelectual|intellectual\s+property|ip\b|copyright)"
            ),
            re.compile(
                r"(?:assign\w*|transfer\w*)[^.\n]{0,100}(?:all\s+)?(?:intellectual\s+property|ip\b)[^.\n]{0,100}(?:upon\s+creation|regardless\s+of\s+payment|irrevocabl\w*)"
            ),
        ],
        "recommendation": (
            "Condiciona explícitamente la transferencia de propiedad intelectual al pago íntegro y efectivo de todas las facturas."
        ),
    },
    {
        "code": "abusive_non_compete",
        "title": "Exclusividad o no-competencia abusiva",
        "severity": "ALTA",
        "weight": 16,
        "patterns": [
            re.compile(r"exclusividad\s+total"),
            re.compile(r"no[-\s]?competencia"),
            re.compile(r"non[-\s]?compete"),
            re.compile(r"exclusive\s+services"),
            re.compile(r"exclusiv\w+[^.\n]{0,80}(?:industria|sector|meses|anos|years|months)"),
        ],
        "recommendation": (
            "Elimina exclusividad/no-competencia amplia para trabajo freelance, o acótala estrictamente a competidores directos con compensación adicional."
        ),
    },
    {
        "code": "long_or_undefined_payment",
        "title": "Plazos de pago >45-60 días o indefinidos",
        "severity": "ALTA",
        "weight": 16,
        "patterns": [
            re.compile(r"(?:net\s*|dentro\s+de\s+los\s+|plazo\s+de\s+)(?:[5-9]\d|\d{3,})\s*(?:dias|days)?"),
            re.compile(r"pay[-\s]?when[-\s]?paid"),
            re.compile(r"cuando\s+el\s+cliente\s+reciba\s+el\s+pago"),
            re.compile(r"plazo\s+de\s+pago\s+indefinido"),
            re.compile(r"sin\s+fecha\s+fija\s+de\s+pago"),
        ],
        "recommendation": (
            "Negocia pago Net 15 o Net 30 (idealmente 50% anticipo / 50% contra entrega) y elimina cláusulas 'pay-when-paid'."
        ),
    },
    {
        "code": "unlimited_liability",
        "title": "Penalidades o indemnización ilimitada",
        "severity": "CRÍTICA",
        "weight": 20,
        "patterns": [
            re.compile(r"responsabilidad\s+ilimitada"),
            re.compile(r"indemniz\w+[^.\n]{0,80}(?:ilimitad\w*|sin\s+tope|sin\s+limite)"),
            re.compile(r"unlimited\s+liability"),
            re.compile(r"indemnify[^.\n]{0,80}(?:without\s+limit|uncapped|unlimited)"),
            re.compile(r"sin\s+tope\s+economico"),
        ],
        "recommendation": (
            "Establece un tope máximo de responsabilidad (liability cap) equivalente a los honorarios pagados en los últimos 3-6 meses o al valor total del contrato."
        ),
    },
    {
        "code": "unilateral_termination",
        "title": "Terminación unilateral sin aviso ni pago del trabajo hecho",
        "severity": "ALTA",
        "weight": 16,
        "patterns": [
            re.compile(
                r"(?:rescindir|terminar|cancelar)[^.\n]{0,100}(?:unilateral\w*|sin\s+previo\s+aviso)[^.\n]{0,100}(?:sin\s+obligacion\s+de\s+pagar|sin\s+pago|trabajo\s+en\s+curso)"
            ),
            re.compile(r"sin\s+previo\s+aviso\s+y\s+sin\s+(?:obligacion\s+de\s+)?pag"),
            re.compile(
                r"terminate[^.\n]{0,90}(?:without\s+notice|at\s+any\s+time)[^.\n]{0,90}(?:without\s+payment|no\s+obligation\s+to\s+pay)"
            ),
        ],
        "recommendation": (
            "Exige preaviso mutuo (15-30 días) y pago obligatorio de todas las horas/hitos ejecutados hasta la fecha de terminación (kill fee)."
        ),
    },
]


def _classify_risk(score: int) -> str:
    if score >= 65:
        return "ALTO"
    if score >= 30:
        return "MEDIO"
    if score > 0:
        return "BAJO"
    return "MÍNIMO"


def scan_contract(text: str, source_name: str = "contrato.md") -> ScanResult:
    """Scan contract text for 6 critical red flags and compute risk_score (0-100)."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    norm_lines = [_normalize(line) for line in lines]

    detected: List[RedFlagMatch] = []
    total_weight = 0

    for rule in _RULES:
        evidence: List[str] = []
        for raw_line, norm_line in zip(lines, norm_lines):
            if any(p.search(norm_line) for p in rule["patterns"]):
                snippet = raw_line if len(raw_line) <= 180 else raw_line[:177] + "..."
                if snippet not in evidence:
                    evidence.append(snippet)

        if evidence:
            total_weight += int(rule["weight"])
            detected.append(
                RedFlagMatch(
                    code=str(rule["code"]),
                    title=str(rule["title"]),
                    severity=str(rule["severity"]),
                    weight=int(rule["weight"]),
                    evidence=evidence[:3],
                    recommendation=str(rule["recommendation"]),
                )
            )

    risk_score = max(0, min(100, total_weight))
    return ScanResult(
        source_name=source_name,
        keyword="CONTRATO",
        risk_score=risk_score,
        risk_level=_classify_risk(risk_score),
        flags_detected=detected,
        disclaimer=LEGAL_DISCLAIMER,
    )


def format_scan_report(result: ScanResult) -> str:
    """Render a ScanResult as a readable terminal report."""
    lines: List[str] = [
        f"# Escaneo de Banderas Rojas en Contrato ({result.keyword})",
        f"Archivo: {result.source_name}",
        f"Risk Score: {result.risk_score}/100 (Nivel: {result.risk_level}) | Banderas detectadas: {len(result.flags_detected)}/6",
        "",
    ]

    if result.flags_detected:
        for idx, flag in enumerate(result.flags_detected, start=1):
            lines.append(f"## {idx}. [{flag.severity}] {flag.title} (`{flag.code}`, +{flag.weight} pts)")
            for ev in flag.evidence:
                lines.append(f"   - Evidencia: \"{ev}\"")
            lines.append(f"   - Recomendación práctica: {flag.recommendation}")
            lines.append("")
    else:
        lines.append("No se detectaron las 6 banderas rojas críticas en el escaneo heurístico offline.")
        lines.append("")

    lines.append(f"> {result.disclaimer}")
    return "\n".join(lines) + "\n"
