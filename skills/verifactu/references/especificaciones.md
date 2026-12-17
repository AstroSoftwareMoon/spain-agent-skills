# VERI*FACTU — referencia técnica resumida

> Resumen orientativo. Fuente de verdad: documentación técnica en la sede electrónica de la AEAT (Orden HAC/1177/2024 y sus anexos, XSD `SuministroLR.xsd`, `SuministroInformacion.xsd`).

## Tipos de factura (`TipoFactura`)
| Clave | Significado |
|---|---|
| F1 | Factura completa (arts. 6, 7.2 y 7.3 RD 1619/2012) |
| F2 | Factura simplificada y sin identificación del destinatario (art. 6.1.d) |
| F3 | Factura emitida en sustitución de facturas simplificadas |
| R1 | Rectificativa: error fundado en derecho y art. 80.1, 80.2 y 80.6 LIVA |
| R2 | Rectificativa: art. 80.3 LIVA (concurso) |
| R3 | Rectificativa: art. 80.4 LIVA (créditos incobrables) |
| R4 | Rectificativa: resto |
| R5 | Rectificativa en facturas simplificadas |

Rectificativas: `TipoRectificativa` = `S` (sustitución) o `I` (diferencias).

## Campos clave del registro de alta
- `IDFactura` → `IDEmisorFactura` (NIF), `NumSerieFactura` (máx. 60), `FechaExpedicionFactura` (DD-MM-AAAA)
- `NombreRazonEmisor`, `TipoFactura`, `DescripcionOperacion`
- `Destinatarios` (NIF o IDOtro para extranjeros) — no en F2
- `Desglose` → `DetalleDesglose`: `Impuesto` (01 IVA, 02 IPSI, 03 IGIC, 05 otros), `ClaveRegimen` (01 general, 02 exportación, …), `CalificacionOperacion` (S1 sujeta no exenta, S2 inversión sujeto pasivo, N1/N2 no sujeta) u `OperacionExenta` (E1–E6), `TipoImpositivo`, `BaseImponibleOimporteNoSujeto`, `CuotaRepercutida`
- `CuotaTotal`, `ImporteTotal`
- `Encadenamiento` → `PrimerRegistro = S` o `RegistroAnterior` (IDEmisorFactura, NumSerieFactura, FechaExpedicionFactura, Huella)
- `SistemaInformatico` (nombre, NIF productor, IdSistemaInformatico, Version, NumeroInstalacion, TipoUsoPosibleSoloVerifactu, …)
- `FechaHoraHusoGenRegistro`, `TipoHuella` = `01` (SHA-256), `Huella`

## Ejemplos oficiales de huella (para tests)
| Registro | Huella |
|---|---|
| Alta 12345678/G33, primer registro, ts 2024-01-01T19:20:30+01:00 | `3C464DAF61ACB827C65FDA19F352A4E3BDC2C640E9E9FC4CC058073F38F12F60` |
| Alta 12345679/G34, encadenado al anterior, ts 2024-01-01T19:20:35+01:00 | `F7B94CFD8924EDFF273501B01EE5153E4CE8F259766F88CF6ACB8935802A2B97` |

(NIF emisor `89890001K`, fecha 01-01-2024, F1, cuota 12.35, importe 123.45.)

## QR
- URL: `https://www2.agenciatributaria.gob.es/wlpl/TIKE-CONT/ValidarQR?nif=…&numserie=…&fecha=DD-MM-AAAA&importe=…` (pruebas: `https://prewww2.aeat.es/...`).
- Parámetros codificados en URL (el `/` de la serie → `%2F`). Importe con punto decimal.
- ISO/IEC 18004, corrección de errores nivel **M**, tamaño **30×30 a 40×40 mm**, al inicio de la factura.
- Leyenda en modalidad VERI*FACTU: "Factura verificable en la sede electrónica de la AEAT" o "VERI*FACTU".
- Generar el PNG: `pip install qrcode` → `qrcode.make(url, error_correction=qrcode.constants.ERROR_CORRECT_M)`.

## Checklist de adaptación de un SIF
- [ ] Registro de alta generado al expedir cada factura (no al cobrarla).
- [ ] Encadenamiento global por emisor (NIF), orden estrictamente secuencial, sin huecos.
- [ ] Huella calculada con los valores exactos del XML.
- [ ] Registro de anulación y subsanación (`Subsanacion = S`) / rechazo previo soportados.
- [ ] QR + leyenda en factura impresa y PDF.
- [ ] Envío SOAP con certificado (modalidad VERI*FACTU), gestión de respuestas `Correcto` / `AceptadoConErrores` / `Incorrecto` y reintentos; respetar el tiempo de espera entre envíos que devuelve la AEAT (`TiempoEsperaEnvio`) y máximo 1.000 registros por envío.
- [ ] Modalidad no VERI*FACTU: firma XAdES de cada registro + registro de eventos.
- [ ] Declaración responsable del productor accesible desde el propio software.
- [ ] Sin funcionalidades para alterar/borrar registros sin dejar rastro.

## Errores típicos
- Formatear importes distinto en la huella y en el XML (`123.4` vs `123.40`).
- Usar hora sin huso o en UTC con `Z` cuando el XML lleva `+01:00`.
- Huella en minúsculas.
- Reiniciar la cadena por serie: la cadena es **por sistema/obligado**, no por serie.
