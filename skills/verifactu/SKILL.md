---
name: verifactu
description: Reglas de facturación VERI*FACTU en España (registros de alta y anulación, encadenamiento por huella, QR, plazos). Usar al programar o revisar software de facturación español, o al responder dudas sobre la obligación.
---

# VERI*FACTU

Sistema de la AEAT (Agencia Tributaria) para que los programas de facturación generen registros íntegros y trazables. No confundir con la factura electrónica B2B (Ley Crea y Crece), que es otra obligación distinta.

## Ideas clave
- Cada factura genera un **registro de facturación de alta**; si se anula, un **registro de anulación**. No se borra nada: se encadena.
- Cada registro lleva una **huella (hash SHA-256)** calculada sobre campos del registro y la huella del registro anterior. Esa cadena es lo que hace detectable cualquier manipulación.
- La factura impresa o en PDF lleva un **código QR** con datos básicos y la leyenda «VERI*FACTU» cuando los registros se remiten a la AEAT.
- Dos modalidades: **VERI*FACTU** (remisión inmediata de registros a la AEAT) y **No VERI*FACTU** (conservación local con los mismos requisitos de integridad, firma de registros y registro de eventos).
- Afecta a empresarios y profesionales que usan sistemas informáticos de facturación, con excepciones (por ejemplo, quienes ya están en el SII).

## Plazos
Los plazos se han aplazado varias veces por real decreto-ley. **No des una fecha de memoria**: verifica siempre la vigente en la AEAT o el BOE antes de responder, y di la fecha de tu comprobación.

## Al programar
- Nunca permitas editar o borrar una factura emitida: corrección = factura rectificativa o registro de anulación.
- La huella se calcula con el formato exacto de la especificación técnica de la AEAT (orden de campos, codificación UTF-8, separadores). No improvises el formato.
- Guarda la cadena completa: perder un registro rompe la verificación de todos los siguientes.
- En pruebas usa el entorno de preproducción de la AEAT, nunca datos reales de clientes.

## Fuentes
- AEAT, «Sistemas Informáticos de Facturación (SIF) y VERI*FACTU»: sede.agenciatributaria.gob.es
- Reglamento: Real Decreto 1007/2023 y orden ministerial de desarrollo. Verifica modificaciones en el BOE.
