---
name: verifactu
description: Ayuda a cumplir VERI*FACTU (Reglamento de sistemas informáticos de facturación, RD 1007/2023, Orden HAC/1177/2024) en España. Calcula la huella SHA-256 encadenada de registros de alta y anulación, genera la URL del código QR de la AEAT, verifica cadenas de registros y revisa software de facturación. Úsala cuando el usuario mencione Verifactu, VERI*FACTU, Veri-factu, ley antifraude, Ley 11/2021, SIF, registro de facturación, huella/hash de factura, QR tributario, TicketBAI vs Verifactu o adaptar un ERP/TPV/facturador a la AEAT.
license: MIT
---

# VERI*FACTU — facturación verificable (AEAT)

## Qué es (contexto rápido)
- **Base legal**: Ley 11/2021 antifraude (art. 29.2.j LGT), **RD 1007/2023** (Reglamento de requisitos de los sistemas informáticos de facturación, RRSIF), **Orden HAC/1177/2024** (especificaciones técnicas).
- **Calendario** (RDL 15/2025, `BOE-A-2025-24446`, que modifica el RD 1007/2023): sistemas adaptados **antes del 1 de enero de 2027** para contribuyentes del Impuesto sobre Sociedades (art. 3.1.a) y **antes del 1 de julio de 2027** para el resto (autónomos/IRPF, etc.). Antes de afirmar plazos, comprueba con la skill `boe` o la sede de la AEAT por si hay cambios posteriores.
- **Quién**: empresarios y profesionales que facturan con software. **Excluidos**: quienes están en SII, territorios forales con TicketBAI/BATUZ (País Vasco, Navarra), y quien factura sin sistema informático.
- **Dos modalidades**:
  1. **VERI*FACTU**: el SIF envía cada registro a la AEAT en tiempo (casi) real. Requisitos de conservación y firma más ligeros.
  2. **No VERI*FACTU**: registros firmados electrónicamente (XAdES), registro de eventos, conservación y remisión a requerimiento.
- **Sanción**: hasta 50.000 € por ejercicio al usuario de software no conforme; hasta 150.000 € al productor/comercializador (art. 201 bis LGT).

## Qué debe hacer un SIF
1. Generar un **registro de facturación de alta** por cada factura (y de **anulación** cuando proceda) en el momento de expedirla.
2. **Encadenar** cada registro con la huella del anterior (SHA-256) → integridad e inalterabilidad.
3. Imprimir en la factura un **QR** con la URL de cotejo y, si es modalidad VERI*FACTU, la leyenda **"Factura verificable en la sede electrónica de la AEAT"** o **"VERI*FACTU"**.
4. Remitir los registros a la AEAT (servicio web SOAP, certificado electrónico) en modalidad VERI*FACTU.
5. Disponer de **declaración responsable** del productor del software.

## Herramienta: `scripts/verifactu.py` (solo stdlib)

```bash
# Huella de un registro de alta (primer registro → --prev vacío)
python scripts/verifactu.py alta --nif 89890001K --num 12345678/G33 --fecha 01-01-2024 \
  --tipo F1 --cuota 12.35 --importe 123.45 --ts 2024-01-01T19:20:30+01:00 --debug
# → 3C464DAF61ACB827C65FDA19F352A4E3BDC2C640E9E9FC4CC058073F38F12F60 (ejemplo oficial AEAT)

# Registro siguiente, encadenado
python scripts/verifactu.py alta ... --prev 3C464DAF61ACB827C65FDA19F352A4E3BDC2C640E9E9FC4CC058073F38F12F60

# Anulación
python scripts/verifactu.py anulacion --nif 89890001K --num 12345679/G34 --fecha 01-01-2024 --prev <huella> --ts ...

# URL para el QR (añade --pruebas para el entorno de pruebas)
python scripts/verifactu.py qr --nif 89890001K --num 12345678/G33 --fecha 01-01-2024 --importe 241.40

# Verificar una cadena exportada (JSON: lista de registros)
python scripts/verifactu.py cadena registros.json
```

También es importable: `from verifactu import huella_alta, huella_anulacion, url_qr, verificar_cadena`.

## Reglas de la huella (no te equivoques aquí)
- Cadena `campo=valor` unida con `&`, **en este orden exacto**:
  - Alta: `IDEmisorFactura, NumSerieFactura, FechaExpedicionFactura, TipoFactura, CuotaTotal, ImporteTotal, Huella, FechaHoraHusoGenRegistro`
  - Anulación: `IDEmisorFacturaAnulada, NumSerieFacturaAnulada, FechaExpedicionFacturaAnulada, Huella, FechaHoraHusoGenRegistro`
- Los valores se recortan (trim) y se usan **exactamente igual que en el XML** enviado (mismo formato de importe).
- `Huella` = huella del registro anterior (vacío en el primero). Fecha `DD-MM-AAAA`. Timestamp ISO 8601 **con huso** (`+01:00`).
- SHA-256 sobre UTF-8, resultado en **hexadecimal en mayúsculas** (64 caracteres).

Más detalle (tipos de factura, claves, campos del XML, errores típicos): `references/especificaciones.md`.

## Al programar
- Nunca permitas editar o borrar una factura emitida: corrección = factura rectificativa o registro de anulación.
- Guarda la cadena completa: perder un registro rompe la verificación de todos los siguientes.
- En pruebas usa el entorno de preproducción de la AEAT (`--pruebas`), nunca datos reales de clientes.

## Cómo responder
- No confundas VERI*FACTU con la factura electrónica B2B (Ley Crea y Crece): son obligaciones distintas.
- Si piden adaptar su software: lista de comprobación de `references/especificaciones.md` + código usando el script.
- No inventes endpoints SOAP ni versiones de XSD: remite a la documentación técnica de la AEAT (sede.agenciatributaria.gob.es → VERI*FACTU → Información técnica).
- Distingue siempre VERI*FACTU (AEAT) de TicketBAI (Diputaciones forales) y SII.
