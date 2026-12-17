#!/usr/bin/env python3
"""Cliente mínimo de la API de Datos Abiertos del BOE (stdlib only).

Documentación oficial: https://www.boe.es/datosabiertos/

Uso CLI:
  python boe.py sumario [AAAAMMDD]  [--seccion 1] [--buscar texto] [--json]
  python boe.py borme   [AAAAMMDD]  [--json]
  python boe.py documento BOE-A-2023-24840          # metadatos + texto (XML del diario)
  python boe.py ley BOE-A-2015-10565 [--indice] [--bloque a1]   # legislación consolidada
  python boe.py buscar-ley "protección de datos" [--limit 10]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date

BASE = "https://www.boe.es"
API = f"{BASE}/datosabiertos/api"
UA = "spain-agent-skills/1.0 (+https://github.com/AstroSoftwareMoon/spain-agent-skills)"

SECCIONES = {
    "1": "I. Disposiciones generales",
    "2A": "II.A Autoridades y personal - Nombramientos, situaciones e incidencias",
    "2B": "II.B Autoridades y personal - Oposiciones y concursos",
    "3": "III. Otras disposiciones",
    "4": "IV. Administración de Justicia",
    "5A": "V.A Anuncios - Contratación del Sector Público",
    "5B": "V.B Anuncios - Otros anuncios oficiales",
    "5C": "V.C Anuncios particulares",
    "T": "Tribunal Constitucional",
}


def _get(url: str, accept: str = "application/json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
    if "json" in accept:
        data = json.loads(body)
        status = data.get("status", {})
        if str(status.get("code", "200")) != "200":
            raise RuntimeError(f"BOE API: {status}")
        return data.get("data", data)
    return body.decode("utf-8", "replace")


def _fecha(f: str | None) -> str:
    f = (f or date.today().strftime("%Y%m%d")).replace("-", "")
    if not re.fullmatch(r"\d{8}", f):
        raise SystemExit("Fecha en formato AAAAMMDD")
    return f


def _as_list(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


def _items(nodo, ctx=None):
    """Recorre el sumario y devuelve cada disposición con su sección y departamento."""
    ctx = dict(ctx or {})
    if isinstance(nodo, list):
        for n in nodo:
            yield from _items(n, ctx)
        return
    if not isinstance(nodo, dict):
        return
    if "identificador" in nodo and "titulo" in nodo:
        url_pdf = nodo.get("url_pdf")
        yield {
            "id": nodo["identificador"],
            "titulo": nodo["titulo"],
            **ctx,
            "url_html": nodo.get("url_html"),
            "url_pdf": url_pdf.get("texto") if isinstance(url_pdf, dict) else url_pdf,
        }
        return
    if "codigo" in nodo and "nombre" in nodo and ("departamento" in nodo):
        ctx["seccion"] = nodo["codigo"]
        ctx["seccion_nombre"] = nodo["nombre"]
    elif "nombre" in nodo and ("epigrafe" in nodo or "item" in nodo) and "seccion" in ctx:
        key = "epigrafe" if "departamento" in ctx else "departamento"
        ctx[key] = nodo["nombre"]
    for k, v in nodo.items():
        if isinstance(v, (dict, list)) and k not in ("metadatos", "url_pdf"):
            yield from _items(v, ctx)


def sumario(fecha: str | None = None, seccion: str | None = None, buscar: str | None = None, diario="boe"):
    data = _get(f"{API}/{diario}/sumario/{_fecha(fecha)}")
    res = list(_items(data.get("sumario", data)))
    if seccion:
        res = [r for r in res if str(r.get("seccion", "")).upper() == seccion.upper()]
    if buscar:
        b = buscar.lower()
        res = [r for r in res if b in (r["titulo"] + " " + r.get("departamento", "")).lower()]
    return res


def documento(id_: str) -> dict:
    """Documento del diario (BOE-A-…, BOE-B-…) vía el XML público."""
    xml = _get(f"{BASE}/diario_boe/xml.php?id={urllib.parse.quote(id_)}", accept="application/xml")
    root = ET.fromstring(xml)
    meta_el = root.find("metadatos")
    meta = {e.tag: (e.text or "").strip() for e in (meta_el if meta_el is not None else [])}
    texto_el = root.find("texto")
    texto = "\n\n".join(" ".join(p.itertext()).strip() for p in (texto_el if texto_el is not None else []))
    return {"id": id_, "metadatos": meta, "texto": texto,
            "url": f"{BASE}/diario_boe/txt.php?id={id_}"}


def ley(id_: str, indice=False, bloque: str | None = None):
    """Legislación consolidada (texto vigente con todas sus modificaciones)."""
    base = f"{API}/legislacion-consolidada/id/{urllib.parse.quote(id_)}"
    if indice:
        data = _get(f"{base}/texto/indice")
        bloques = data[0].get("bloque", []) if isinstance(data, list) and data else data
        return "\n".join(f"{b.get('id'):<8} {b.get('titulo')}" for b in _as_list(bloques))
    if bloque:
        xml = _get(f"{base}/texto/bloque/{urllib.parse.quote(bloque)}", accept="application/xml")
        root = ET.fromstring(xml)
        cuerpo = root.find("data")
        cuerpo = cuerpo if cuerpo is not None else root
        return "\n".join(t.strip() for t in cuerpo.itertext() if t.strip())
    return _get(f"{base}/metadatos")


def buscar_ley(texto: str, limit: int = 10):
    seguro = re.sub(r'([+\-=&|><!(){}\[\]^"~*?:\\/])', r"\\\1", texto)
    q = {"query": {"query_string": {"query": f"titulo:({seguro})", "default_operator": "AND"}},
         "sort": [{"fecha_actualizacion": "desc"}]}
    url = f"{API}/legislacion-consolidada?" + urllib.parse.urlencode(
        {"query": json.dumps(q, ensure_ascii=False), "limit": limit, "offset": 0})
    data = _get(url)
    return [{"id": d.get("identificador"), "titulo": d.get("titulo"), "rango": (d.get("rango") or {}).get("texto")
             if isinstance(d.get("rango"), dict) else d.get("rango"),
             "fecha_disposicion": d.get("fecha_disposicion"), "vigencia_agotada": d.get("vigencia_agotada"),
             "url": d.get("url_html_consolidada")} for d in _as_list(data) if isinstance(d, dict)]


def _print(obj, as_json):
    if as_json or not isinstance(obj, list):
        print(json.dumps(obj, ensure_ascii=False, indent=2) if not isinstance(obj, str) else obj)
        return
    for r in obj:
        if "rango" in r:  # resultado de buscar-ley
            estado = " · VIGENCIA AGOTADA" if r.get("vigencia_agotada") == "S" else ""
            print(f"{r['id']} · {r.get('rango') or ''}{estado}\n    {r['titulo']}\n    {r.get('url') or ''}")
            continue
        print(f"[{r.get('seccion', '')}] {r['id']} · {r.get('departamento', '')}\n    {r['titulo']}\n    {r.get('url_pdf') or r.get('url_html') or r.get('url') or ''}")
    print(f"\n{len(obj)} resultados")


def _main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sumario"); s.add_argument("fecha", nargs="?"); s.add_argument("--seccion")
    s.add_argument("--buscar"); s.add_argument("--json", action="store_true")
    b = sub.add_parser("borme"); b.add_argument("fecha", nargs="?"); b.add_argument("--json", action="store_true")
    d = sub.add_parser("documento"); d.add_argument("id")
    l = sub.add_parser("ley"); l.add_argument("id"); l.add_argument("--indice", action="store_true"); l.add_argument("--bloque")
    q = sub.add_parser("buscar-ley"); q.add_argument("texto"); q.add_argument("--limit", type=int, default=10)
    q.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    try:
        if a.cmd == "sumario":
            _print(sumario(a.fecha, a.seccion, a.buscar), a.json)
        elif a.cmd == "borme":
            _print(sumario(a.fecha, diario="borme"), a.json)
        elif a.cmd == "documento":
            _print(documento(a.id), True)
        elif a.cmd == "ley":
            _print(ley(a.id, a.indice, a.bloque), True)
        elif a.cmd == "buscar-ley":
            _print(buscar_ley(a.texto, a.limit), a.json)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print("Sin publicación para esa fecha/ID (domingos no hay BOE).", file=sys.stderr)
            return 2
        raise
    return 0


if __name__ == "__main__":
    sys.exit(_main())
