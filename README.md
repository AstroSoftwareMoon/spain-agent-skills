<div align="center">

<img src="assets/social-preview.png" alt="Spain Agent Skills — VERI*FACTU, DNI/NIE/CIF/IBAN, BOE y SQL en español para agentes de IA" width="100%">

# 🇪🇸 Spain Agent Skills

**Skills para agentes de IA aplicadas a España** — VERI\*FACTU, validación de DNI / NIE / CIF / IBAN, BOE y SQL en español.
Listas para **Claude Code, Claude.ai, Claude Agent SDK, OpenAI Codex, Cursor, Gemini CLI** y cualquier agente compatible con `SKILL.md`.

[![tests](https://github.com/AstroSoftwareMoon/spain-agent-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/AstroSoftwareMoon/spain-agent-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/licencia-MIT-C8102E.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-F1BF00.svg)
![Sin dependencias](https://img.shields.io/badge/dependencias-0-C8102E.svg)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-F1BF00.svg)](#-instalación)

[Instalación](#-instalación) · [Skills](#-skills) · [Ejemplos](#-ejemplos-de-uso) · [English](#-english)

</div>

---

Los LLM se equivocan con lo "muy español": calculan mal la letra del DNI, inventan el formato de la huella de **VERI\*FACTU**, citan leyes derogadas del **BOE** o rompen las búsquedas con tildes en **SQL**. Este repo empaqueta ese conocimiento en *skills* con **scripts deterministas (Python, solo stdlib)** para que tu agente acierte a la primera.

<img src="assets/demo.png" alt="Demo: validar DNI, NIE, CIF e IBAN y calcular la huella VERI*FACTU" width="100%">

## 🧩 Skills

| Skill | Qué hace | Cuándo se activa |
|---|---|---|
| 🧾 [**verifactu**](skills/verifactu/SKILL.md) | Huella **SHA-256 encadenada** de registros de alta/anulación (verificada con los ejemplos oficiales de la AEAT), URL del **QR**, verificación de cadenas, checklist de adaptación de software (RD 1007/2023, Orden HAC/1177/2024). | "Verifactu", "ley antifraude", "huella de factura", "QR AEAT", adaptar ERP/TPV |
| 🪪 [**validar-documentos-es**](skills/validar-documentos-es/SKILL.md) | Valida y corrige **DNI, NIE, NIF, CIF**, NIF K/L/M, **IBAN**, **CCC** y **código postal**; tipo de sociedad, provincia, IBAN desde CCC, validación en SQL. | "valida este DNI", limpiar CRM, alta de clientes/proveedores |
| 📜 [**boe**](skills/boe/SKILL.md) | API de Datos Abiertos del **BOE y BORME**: sumario del día por sección, documentos `BOE-A-…`, **legislación consolidada** vigente por artículos. | "¿qué sale hoy en el BOE?", oposiciones, subvenciones, "qué dice el art. X de la ley Y" |
| 🗄️ [**sql-en-espanol**](skills/sql-en-espanol/SKILL.md) | **Text-to-SQL en español**: tildes y ñ (collations), fechas DD/MM, IVA/IRPF, trimestres fiscales (303, 347), dos apellidos, **provincias y CCAA (INE)** con tablas maestras listas. Además enseña SQL y traduce **AstroSQL ↔ MariaDB** ([AstroDB](https://github.com/AstroSoftwareMoon/AstroDB)). | "sácame la facturación del 3T por comunidad", aprender SQL en español |

## 🚀 Instalación

### Claude Code (plugin)
```bash
/plugin marketplace add AstroSoftwareMoon/spain-agent-skills
/plugin install spain-skills@spain-agent-skills
```

### Claude Code / cualquier agente (copiar carpetas)
```bash
git clone https://github.com/AstroSoftwareMoon/spain-agent-skills
cp -r spain-agent-skills/skills/* ~/.claude/skills/        # personal
# o: cp -r spain-agent-skills/skills/* .claude/skills/     # por proyecto
```

### Claude.ai
Comprime la carpeta de la skill (`zip -r verifactu.zip skills/verifactu`) y súbela en **Ajustes → Capacidades → Skills**.

### Otros agentes (Codex, Cursor, Gemini CLI, OpenCode…)
Cada skill es una carpeta autocontenida con `SKILL.md` (frontmatter `name` + `description`) y scripts en `scripts/`. Apunta tu agente a `skills/` o copia el `SKILL.md` en sus reglas/instrucciones (`AGENTS.md`, `.cursor/rules`…).

### Como librería Python
```bash
python skills/validar-documentos-es/scripts/validar.py B12345674
python skills/verifactu/scripts/verifactu.py qr --nif 89890001K --num 12345678/G33 --fecha 01-01-2024 --importe 241.40
python skills/boe/scripts/boe.py sumario --seccion 2B
```

## 💬 Ejemplos de uso

> **Tú:** Revisa este CSV de proveedores y dime qué NIF e IBAN están mal.
> **Agente:** *(usa `validar-documentos-es`)* 3 de 120 tienen errores: `B1234567**5**` (control debería ser 4)…

> **Tú:** Tengo un TPV en Node. ¿Qué me falta para VERI\*FACTU?
> **Agente:** *(usa `verifactu`)* checklist + función de huella encadenada + generación del QR, con tests contra los ejemplos de la AEAT.

> **Tú:** ¿Ha salido hoy alguna convocatoria de oposiciones de Hacienda en el BOE?
> **Agente:** *(usa `boe`)* consulta la sección II.B del sumario de hoy y te da los `BOE-A-…` con enlace.

> **Tú:** Facturación por comunidad autónoma del tercer trimestre, de mayor a menor.
> **Agente:** *(usa `sql-en-espanol`)* SQL con rango de fechas semiabierto, base imponible sin IVA y join a provincias por código postal.

## 🧪 Tests
```bash
python -m unittest discover -s tests -v
```
Incluye los ejemplos oficiales de huella de la especificación técnica de la AEAT.

## 🗺️ Roadmap
- [ ] TicketBAI / BATUZ (País Vasco y Navarra)
- [ ] SII (Suministro Inmediato de Información)
- [ ] Factura electrónica B2B (Ley Crea y Crece, Facturae / UBL)
- [ ] Modelos AEAT (303, 130, 111, 347, 390) y calendario del contribuyente
- [ ] Seguridad Social: NAF/NUSS, cotizaciones
- [ ] Catastro (referencia catastral) y CUPS
- [ ] Festivos nacionales/autonómicos y días hábiles (LPAC)

¿Echas algo en falta? Abre un *issue* o un PR: cada skill es solo una carpeta con un `SKILL.md`.

## ⚠️ Aviso
Herramientas orientativas, no asesoramiento fiscal ni jurídico. Contrasta siempre con la AEAT y el BOE. Las validaciones de identificadores comprueban el algoritmo, no que el titular exista.

---

## 🇬🇧 English

**Spain Agent Skills** is a collection of [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills) that teach AI agents (Claude Code, Claude.ai, Codex, Cursor, Gemini CLI…) Spain-specific tasks with deterministic, dependency-free Python scripts:

- **verifactu** — Spanish e-invoicing anti-fraud regulation (VERI\*FACTU / Verifactu): chained SHA-256 invoice record hash, AEAT QR code URL, chain verification, compliance checklist.
- **validar-documentos-es** — Spanish ID validation: DNI, NIE, NIF, CIF, IBAN, CCC bank account, postal code.
- **boe** — Spain's Official State Gazette (BOE) and BORME open-data API: daily summary, documents, consolidated legislation.
- **sql-en-espanol** — Spanish-language text-to-SQL: accents/collations, Spanish dates and decimals, VAT/fiscal quarters, INE province and region master data.

Install in Claude Code: `/plugin marketplace add AstroSoftwareMoon/spain-agent-skills`.

<sub>Palabras clave: verifactu python, verifactu hash, huella verifactu, qr verifactu, ley antifraude, validar dni, validar nie, validar cif, validar nif, validar iban, calcular letra dni, api boe, datos abiertos boe, borme, text to sql español, nl2sql spanish, claude skills, agent skills, mcp, chatgpt, ia españa.</sub>

## Licencia
[MIT](LICENSE) — por [AstroSoftwareMoon](https://github.com/AstroSoftwareMoon). Úsalo, forkéalo y mejóralo. Si te ahorra tiempo, deja una ⭐.
