---
name: boe
description: Consulta el Boletín Oficial del Estado (BOE) y el BORME con la API oficial de Datos Abiertos — sumario del día por sección, búsqueda de disposiciones, texto de un documento BOE-A-…, legislación consolidada vigente (leyes, reales decretos, órdenes) por artículos, y sumario del Registro Mercantil. Úsala cuando el usuario pregunte qué ha salido hoy en el BOE, busque una ley o real decreto español, necesite el texto vigente de un artículo, oposiciones/convocatorias, ayudas, subvenciones, licitaciones o actos del BORME.
license: MIT
---

# BOE — Boletín Oficial del Estado

Fuente: API de Datos Abiertos del BOE (`https://www.boe.es/datosabiertos/`), sin clave. Script: `scripts/boe.py` (solo stdlib).

## Comandos

```bash
python scripts/boe.py sumario                      # sumario de hoy
python scripts/boe.py sumario 20261216 --seccion 2B   # oposiciones y concursos de un día
python scripts/boe.py sumario --buscar "subvenciones" --json
python scripts/boe.py borme 20261216               # sumario del BORME
python scripts/boe.py documento BOE-A-2023-24840   # texto completo de una disposición del diario
python scripts/boe.py buscar-ley "protección de datos"
python scripts/boe.py ley BOE-A-2018-16673 --indice       # índice de bloques (artículos) de la LOPDGDD
python scripts/boe.py ley BOE-A-2018-16673 --bloque a6    # texto vigente de un bloque/artículo
```

## Secciones del BOE
| Código | Sección |
|---|---|
| 1 | I. Disposiciones generales (leyes, RD, órdenes) |
| 2A | II.A Nombramientos, situaciones e incidencias |
| 2B | II.B Oposiciones y concursos |
| 3 | III. Otras disposiciones (ayudas, convenios, subvenciones) |
| 4 | IV. Administración de Justicia |
| 5A | V.A Contratación del Sector Público |
| 5B | V.B Otros anuncios oficiales |
| 5C | V.C Anuncios particulares |
| T | Tribunal Constitucional |

## Endpoints usados
- `GET /datosabiertos/api/boe/sumario/{AAAAMMDD}` · `GET /datosabiertos/api/borme/sumario/{AAAAMMDD}` (cabecera `Accept: application/json`)
- `GET /datosabiertos/api/legislacion-consolidada?query=…&limit=…` — búsqueda
- `GET /datosabiertos/api/legislacion-consolidada/id/{ID}/metadatos | /texto/indice | /texto/bloque/{bloque}`
- `GET /diario_boe/xml.php?id={ID}` — XML de una disposición publicada

## Cómo responder
- Regla de oro: **ninguna ley, artículo, plazo o fecha de memoria**. Si no lo has leído en una fuente oficial en esta conversación, búscalo con el script o dilo.
- Distingue fecha de publicación, de entrada en vigor y de aplicación: no son la misma.
- Un real decreto-ley necesita convalidación del Congreso en 30 días; si está pendiente, dilo.
- Lo autonómico no está en el BOE: BOJA, DOGC, BOCM, DOGV… Plazos de oposiciones y ayudas: manda la convocatoria concreta.
- Formato: 1) qué dice en lenguaje llano, 2) cita exacta (ID y artículo), 3) desde cuándo y a quién aplica, 4) qué no has podido verificar.
- Cita **siempre** el identificador (`BOE-A-AAAA-NNNNN`), el título y el enlace `https://www.boe.es/buscar/act.php?id=…` (consolidada) o `https://www.boe.es/diario_boe/txt.php?id=…` (diario).
- Para preguntas sobre "qué dice la ley hoy", usa **legislación consolidada** (texto vigente), no la publicación original del diario, que puede estar modificada.
- `vigencia_agotada = N` **no garantiza** que la norma no esté derogada (p. ej. la LO 15/1999 aparece así). Antes de citarla como vigente, revisa el análisis (`/id/{ID}/analisis`, referencias posteriores) o el aviso de derogación en `act.php`.
- Domingos no hay BOE (404). Si la fecha es hoy y aún no hay sumario, prueba con el día anterior.
- Resume en lenguaje claro, pero no des asesoramiento jurídico definitivo: indica que el texto oficial prevalece.
- Leyes muy consultadas: Constitución `BOE-A-1978-31229` · LPAC 39/2015 `BOE-A-2015-10565` · LRJSP 40/2015 `BOE-A-2015-10566` · LOPDGDD 3/2018 `BOE-A-2018-16673` · Estatuto de los Trabajadores `BOE-A-2015-11430` · LIVA 37/1992 `BOE-A-1992-28740` · LGT 58/2003 `BOE-A-2003-23186` · Ley de Sociedades de Capital `BOE-A-2010-10544` · Código Civil `BOE-A-1889-4763` · RD 1007/2023 (VERI*FACTU) `BOE-A-2023-24840`.
