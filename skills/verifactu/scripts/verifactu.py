#!/usr/bin/env python3
"""VERI*FACTU helpers (stdlib only).

- Huella (hash SHA-256) encadenada de registros de alta y anulación.
- URL del código QR de cotejo de la factura en la sede de la AEAT.
- Comprobación de una cadena de registros.

Basado en las especificaciones técnicas de la AEAT
("Detalle de las especificaciones técnicas para generación de la huella o hash
de los registros de facturación" y "Características del QR").

Uso CLI:
  python verifactu.py alta --nif 89890001K --num 12345678/G33 --fecha 01-01-2024 \
      --tipo F1 --cuota 12.35 --importe 123.45 --ts 2024-01-01T19:20:30+01:00 [--prev HUELLA]
  python verifactu.py anulacion --nif ... --num ... --fecha ... --ts ... [--prev HUELLA]
  python verifactu.py qr --nif 89890001K --num 12345678/G33 --fecha 01-01-2024 --importe 241.4 [--pruebas]
  python verifactu.py cadena registros.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from decimal import Decimal
from urllib.parse import urlencode

QR_PRODUCCION = "https://www2.agenciatributaria.gob.es/wlpl/TIKE-CONT/ValidarQR"
QR_PRUEBAS = "https://prewww2.aeat.es/wlpl/TIKE-CONT/ValidarQR"

TIPOS_FACTURA = {
    "F1": "Factura completa (art. 6, 7.2 y 7.3 RD 1619/2012)",
    "F2": "Factura simplificada / sin identificación del destinatario (art. 6.1.d)",
    "F3": "Factura emitida en sustitución de facturas simplificadas",
    "R1": "Rectificativa (art. 80.1, 80.2 y error fundado en derecho LIVA)",
    "R2": "Rectificativa (art. 80.3 LIVA, concurso)",
    "R3": "Rectificativa (art. 80.4 LIVA, créditos incobrables)",
    "R4": "Rectificativa (resto)",
    "R5": "Rectificativa en facturas simplificadas",
}


def _v(value) -> str:
    """Valor tal y como se concatena: sin espacios al inicio/fin."""
    return "" if value is None else str(value).strip()


def _importe(value) -> str:
    """Normaliza importes: '1.234,50' o 1234.5 -> '1234.5' sin ceros a la derecha innecesarios.

    La AEAT indica usar el valor tal cual se envía en el XML. Normalizamos a punto
    decimal; si ya envías el importe con otro formato, pásalo igual que en el XML.
    """
    s = _v(value)
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    return s


def cadena_alta(nif, num_serie, fecha, tipo, cuota_total, importe_total, huella_anterior, ts) -> str:
    return "&".join([
        f"IDEmisorFactura={_v(nif)}",
        f"NumSerieFactura={_v(num_serie)}",
        f"FechaExpedicionFactura={_v(fecha)}",
        f"TipoFactura={_v(tipo)}",
        f"CuotaTotal={_importe(cuota_total)}",
        f"ImporteTotal={_importe(importe_total)}",
        f"Huella={_v(huella_anterior)}",
        f"FechaHoraHusoGenRegistro={_v(ts)}",
    ])


def cadena_anulacion(nif, num_serie, fecha, huella_anterior, ts) -> str:
    return "&".join([
        f"IDEmisorFacturaAnulada={_v(nif)}",
        f"NumSerieFacturaAnulada={_v(num_serie)}",
        f"FechaExpedicionFacturaAnulada={_v(fecha)}",
        f"Huella={_v(huella_anterior)}",
        f"FechaHoraHusoGenRegistro={_v(ts)}",
    ])


def sha256_upper(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest().upper()


def huella_alta(**kw) -> str:
    return sha256_upper(cadena_alta(**kw))


def huella_anulacion(**kw) -> str:
    return sha256_upper(cadena_anulacion(**kw))


def url_qr(nif, num_serie, fecha, importe_total, pruebas=False) -> str:
    """URL que se codifica en el QR (ISO/IEC 18004, nivel M, 30-40 mm).

    Debe imprimirse junto al texto "Factura verificable en la sede electrónica de la AEAT"
    o "VERI*FACTU" si el sistema remite los registros a la AEAT.
    """
    base = QR_PRUEBAS if pruebas else QR_PRODUCCION
    importe = Decimal(_importe(importe_total)).quantize(Decimal("0.01"))
    params = {"nif": _v(nif), "numserie": _v(num_serie), "fecha": _v(fecha), "importe": f"{importe}"}
    return f"{base}?{urlencode(params)}"


def ahora_iso() -> str:
    """FechaHoraHusoGenRegistro con huso horario, p. ej. 2026-12-17T10:15:00+01:00."""
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def verificar_cadena(registros: list[dict]) -> list[str]:
    """Recalcula la cadena. Cada registro: {registro: 'alta'|'anulacion', nif, num_serie, fecha,
    tipo_factura, cuota_total, importe_total, ts, huella}.

    Devuelve lista de errores (vacía si la cadena es correcta).
    """
    errores, prev = [], ""
    for i, r in enumerate(registros):
        campos = {k: r.get(k) for k in ("nif", "num_serie", "fecha", "ts")}
        if r.get("registro", "alta") == "alta":
            calc = huella_alta(**campos, tipo=r.get("tipo_factura"), cuota_total=r.get("cuota_total"),
                               importe_total=r.get("importe_total"), huella_anterior=prev)
        else:
            calc = huella_anulacion(**campos, huella_anterior=prev)
        if r.get("huella") and r["huella"].upper() != calc:
            errores.append(f"Registro {i} ({r.get('num_serie')}): huella {r['huella']} != calculada {calc}")
        prev = r.get("huella") or calc
    return errores


def _main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("alta", "anulacion", "qr"):
        s = sub.add_parser(name)
        s.add_argument("--nif", required=True)
        s.add_argument("--num", required=True, help="NumSerieFactura")
        s.add_argument("--fecha", required=True, help="DD-MM-AAAA")
        if name == "alta":
            s.add_argument("--tipo", default="F1", choices=sorted(TIPOS_FACTURA))
            s.add_argument("--cuota", required=True)
            s.add_argument("--importe", required=True)
        if name in ("alta", "anulacion"):
            s.add_argument("--prev", default="", help="Huella del registro anterior (vacío si es el primero)")
            s.add_argument("--ts", default=None, help="FechaHoraHusoGenRegistro ISO 8601 con huso")
            s.add_argument("--debug", action="store_true", help="Muestra la cadena concatenada")
        if name == "qr":
            s.add_argument("--importe", required=True)
            s.add_argument("--pruebas", action="store_true", help="Entorno de pruebas (prewww2.aeat.es)")
    c = sub.add_parser("cadena")
    c.add_argument("fichero", help="JSON con lista de registros")
    a = p.parse_args(argv)

    if a.cmd == "qr":
        print(url_qr(a.nif, a.num, a.fecha, a.importe, a.pruebas))
        return 0
    if a.cmd == "cadena":
        with open(a.fichero, encoding="utf-8") as f:
            errores = verificar_cadena(json.load(f))
        print(json.dumps({"ok": not errores, "errores": errores}, ensure_ascii=False, indent=2))
        return 0 if not errores else 1
    ts = a.ts or ahora_iso()
    if a.cmd == "alta":
        cad = cadena_alta(a.nif, a.num, a.fecha, a.tipo, a.cuota, a.importe, a.prev, ts)
    else:
        cad = cadena_anulacion(a.nif, a.num, a.fecha, a.prev, ts)
    out = {"huella": sha256_upper(cad), "FechaHoraHusoGenRegistro": ts}
    if a.debug:
        out["cadena"] = cad
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(_main())
