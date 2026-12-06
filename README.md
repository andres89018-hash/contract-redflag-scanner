# contract-redflag-scanner

CLI offline en Python (0 dependencias externas) que escanea contratos de freelancers y pymes (en español e inglés) para detectar **6 banderas rojas críticas**, calcular un **`risk_score` (0–100)** y generar un prompt auditor para revisión profunda en cualquier LLM.

> **Aviso legal**: Esta herramienta es únicamente informativa y educativa; **NO constituye ni reemplaza asesoría legal profesional**. Consulta siempre a un abogado antes de firmar un contrato vinculante.

Keyword: `CONTRATO`

## Las 6 banderas rojas que detecta

1. **Renovación automática oculta** (`auto_renewal`)
2. **Cesión total/irrevocable de IP sin pago previo** (`ip_assignment_unpaid`)
3. **Exclusividad o no-competencia abusiva** (`abusive_non_compete`)
4. **Plazos de pago >45–60 días o indefinidos** (`long_or_undefined_payment`)
5. **Penalidades o indemnización ilimitada** (`unlimited_liability`)
6. **Terminación unilateral sin aviso ni pago del trabajo hecho** (`unilateral_termination`)

## Instalación

Requiere Python 3.9+ (solo biblioteca estándar).

```bash
pip install -e .
```

O sin instalar, ejecutando desde `src`:

```bash
PYTHONPATH=src python -m redflag scan examples/contrato-freelance-trampa.md
```

## Uso

### 1. Escanear un contrato (`scan`)

```bash
redflag scan examples/contrato-freelance-trampa.md
```

Con salida JSON y umbral máximo de riesgo (`--fail-above`):

```bash
redflag scan examples/contrato-freelance-trampa.md --json --fail-above 40
```

Si `risk_score > fail-above`, imprime el reporte y termina con código de salida `2`.

### 2. Generar prompt auditor para LLM (`prompt`)

```bash
redflag prompt examples/contrato-freelance-trampa.md
```

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Licencia

Apache License 2.0 — Copyright 2026 Andrés Valero. Ver [LICENSE](LICENSE).
