# Spain Agent Skills 🇪🇸

**Agent skills for Spain** — ready-to-use skills that teach AI agents (Claude Code, Codex, Cursor and any agent that reads `SKILL.md`) how Spanish rules actually work: tax invoicing, ID validation, official gazette, Spanish SQL and more.

**Skills para agentes de IA aplicadas a España** — reglas españolas que los modelos suelen inventarse, escritas de forma clara y verificable.

## Skills

| Skill | What it does |
|---|---|
| [`validar-documentos-es`](skills/validar-documentos-es/SKILL.md) | Validate DNI, NIE, CIF and Spanish IBAN with the real check-digit algorithms |
| [`verifactu`](skills/verifactu/SKILL.md) | VERI*FACTU invoicing rules: record types, hash chain, QR, deadlines |
| [`sql-en-espanol`](skills/sql-en-espanol/SKILL.md) | Teach and translate SQL in Spanish (AstroSQL ↔ MariaDB/MySQL) |
| [`boe`](skills/boe/SKILL.md) | Search and cite Spain's official gazette (BOE) correctly |

## Install

Copy any skill folder into your agent's skills directory, for example:

```bash
git clone https://github.com/AstroSoftwareMoon/spain-agent-skills.git
cp -r spain-agent-skills/skills/validar-documentos-es ~/.claude/skills/
```

Each skill is a single `SKILL.md` file. No dependencies, no telemetry, works offline.

## Why

AI agents are great at generic code and bad at local rules: they invent DNI letters, mix up VERI*FACTU deadlines and cite laws that do not exist. These skills fix that for Spain, one topic at a time, with algorithms and sources instead of guesses.

## Contributing

Corrections and new skills are welcome, especially with an official source (BOE, AEAT, Banco de España) linked in the skill. Keep each skill short, factual and testable.

## License

MIT — by [AstroSoftwareMoon](https://github.com/AstroSoftwareMoon)
