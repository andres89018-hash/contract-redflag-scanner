"""Deep contract audit prompt builder for LLMs."""

from __future__ import annotations

from typing import List

from redflag.scanner import LEGAL_DISCLAIMER, ScanResult


def build_audit_prompt(contract_text: str, scan: ScanResult) -> str:
    """Generate an LLM auditor prompt grounded in the contract and offline scan findings."""
    findings: List[str] = []
    for idx, flag in enumerate(scan.flags_detected, start=1):
        findings.append(f"{idx}. [{flag.severity}] {flag.title} (`{flag.code}`)")
    findings_block = "\n".join(findings) if findings else "Ninguna bandera roja automática detectada."

    return (
        f"Eres un Revisor de Riesgos Contractuales especializado en acuerdos para freelancers y pymes. "
        f"Keyword de sesión: {scan.keyword}.\n\n"
        f"{LEGAL_DISCLAIMER}\n\n"
        f"INSTRUCCIONES DE AUDITORÍA:\n"
        f"1. Revisa el contrato completo de forma crítica pero objetiva, citando exactamente la cláusula o frase problemática.\n"
        f"2. Verifica las 6 áreas críticas: renovación automática, cesión de propiedad intelectual sin pago previo, "
        f"exclusividad/no-competencia, plazos de pago (>45-60 días o pay-when-paid), responsabilidad/indemnización ilimitada "
        f"y terminación unilateral sin aviso ni pago del trabajo ejecutado.\n"
        f"3. Señala también cualquier otra cláusula ambigua (alcance ilimitado / scope creep, jurisdicción desfavorable, multas).\n"
        f"4. Para cada riesgo real, entrega:\n"
        f"   - Explicación en lenguaje simple de por qué perjudica al proveedor.\n"
        f"   - Texto sugerido de contrapropuesta breve y profesional para negociar por correo.\n"
        f"5. Cierra SIEMPRE recordando que esta revisión no sustituye a un abogado.\n\n"
        f"DIAGNÓSTICO PREVIO OFFLINE:\n"
        f"- Archivo: {scan.source_name}\n"
        f"- Risk Score: {scan.risk_score}/100 ({scan.risk_level})\n"
        f"- Banderas detectadas:\n{findings_block}\n\n"
        f"=== TEXTO DEL CONTRATO ===\n"
        f"{contract_text.strip()}\n"
    )
