#!/usr/bin/env python3
"""Validación de identificadores españoles (stdlib only).

Soporta: DNI, NIE, NIF de personas jurídicas (antiguo CIF), NIF especiales (K, L, M),
IBAN (cualquier país, con detalle extra para ES), CCC (Código Cuenta Cliente) y código postal.

Uso CLI:
  python validar.py 12345678Z X1234567L B12345674 ES9121000418450200051332
  python validar.py --json < lista.txt         # uno por línea
  python validar.py --tipo dni 12345678         # calcula la letra que falta
"""
from __future__ import annotations

import json
import re
import sys

LETRAS_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"
LETRAS_CIF_CONTROL = "JABCDEFGHI"

TIPOS_ENTIDAD = {
    "A": "Sociedad anónima", "B": "Sociedad de responsabilidad limitada",
    "C": "Sociedad colectiva", "D": "Sociedad comanditaria",
    "E": "Comunidad de bienes, herencia yacente y demás entidades sin personalidad jurídica",
    "F": "Sociedad cooperativa", "G": "Asociación / fundación",
    "H": "Comunidad de propietarios en régimen de propiedad horizontal",
    "J": "Sociedad civil", "N": "Entidad extranjera",
    "P": "Corporación local", "Q": "Organismo público", "R": "Congregación o institución religiosa",
    "S": "Órgano de la Administración del Estado o de las CCAA",
    "U": "Unión temporal de empresas", "V": "Otros tipos no definidos",
    "W": "Establecimiento permanente de entidad no residente",
}
# Entidades cuyo control es siempre letra / siempre número
CONTROL_LETRA = set("PQRSNW")
CONTROL_NUMERO = set("ABEH")

PROVINCIAS = {
    "01": "Araba/Álava", "02": "Albacete", "03": "Alicante/Alacant", "04": "Almería", "05": "Ávila",
    "06": "Badajoz", "07": "Illes Balears", "08": "Barcelona", "09": "Burgos", "10": "Cáceres",
    "11": "Cádiz", "12": "Castellón/Castelló", "13": "Ciudad Real", "14": "Córdoba", "15": "A Coruña",
    "16": "Cuenca", "17": "Girona", "18": "Granada", "19": "Guadalajara", "20": "Gipuzkoa",
    "21": "Huelva", "22": "Huesca", "23": "Jaén", "24": "León", "25": "Lleida", "26": "La Rioja",
    "27": "Lugo", "28": "Madrid", "29": "Málaga", "30": "Murcia", "31": "Navarra", "32": "Ourense",
    "33": "Asturias", "34": "Palencia", "35": "Las Palmas", "36": "Pontevedra", "37": "Salamanca",
    "38": "Santa Cruz de Tenerife", "39": "Cantabria", "40": "Segovia", "41": "Sevilla", "42": "Soria",
    "43": "Tarragona", "44": "Teruel", "45": "Toledo", "46": "Valencia/València", "47": "Valladolid",
    "48": "Bizkaia", "49": "Zamora", "50": "Zaragoza", "51": "Ceuta", "52": "Melilla",
}

IBAN_LONGITUD = {  # países SEPA más habituales
    "ES": 24, "AD": 24, "PT": 25, "FR": 27, "IT": 27, "DE": 22, "GB": 22, "IE": 22, "NL": 18,
    "BE": 16, "LU": 20, "CH": 21, "AT": 20, "DK": 18, "FI": 18, "SE": 24, "NO": 15, "PL": 28,
    "CZ": 24, "GR": 27, "MT": 31, "MC": 27, "SM": 27, "GI": 23,
}


def limpiar(valor: str) -> str:
    return re.sub(r"[\s\-\./]", "", str(valor)).upper()


def letra_dni(numero: int | str) -> str:
    return LETRAS_DNI[int(numero) % 23]


def _res(valido, tipo, valor, **extra):
    return {"valido": valido, "tipo": tipo, "valor": valor, **extra}


def validar_dni(v: str) -> dict:
    v = limpiar(v)
    m = re.fullmatch(r"(\d{8})([A-Z])", v)
    if not m:
        return _res(False, "DNI", v, error="Formato: 8 dígitos + letra")
    esperada = letra_dni(m[1])
    return _res(m[2] == esperada, "DNI", v, **({} if m[2] == esperada else {"error": f"Letra incorrecta, debería ser {esperada}"}))


def validar_nie(v: str) -> dict:
    v = limpiar(v)
    m = re.fullmatch(r"([XYZ])(\d{7})([A-Z])", v)
    if not m:
        return _res(False, "NIE", v, error="Formato: X/Y/Z + 7 dígitos + letra")
    esperada = letra_dni(str("XYZ".index(m[1])) + m[2])
    return _res(m[3] == esperada, "NIE", v, **({} if m[3] == esperada else {"error": f"Letra incorrecta, debería ser {esperada}"}))


def validar_nif_especial(v: str) -> dict:
    """K (menores de 14 sin DNI), L (residentes en el extranjero), M (extranjeros sin NIE)."""
    v = limpiar(v)
    m = re.fullmatch(r"([KLM])(\d{7})([A-Z])", v)
    if not m:
        return _res(False, "NIF especial", v, error="Formato: K/L/M + 7 dígitos + letra")
    esperada = letra_dni(m[2])
    return _res(m[3] == esperada, "NIF especial", v, subtipo=m[1],
                **({} if m[3] == esperada else {"error": f"Letra incorrecta, debería ser {esperada}"}))


def control_cif(digitos7: str) -> tuple[int, str]:
    pares = sum(int(d) for d in digitos7[1::2])
    impares = sum(sum(divmod(int(d) * 2, 10)) for d in digitos7[0::2])
    c = (10 - (pares + impares) % 10) % 10
    return c, LETRAS_CIF_CONTROL[c]


def validar_cif(v: str) -> dict:
    """NIF de persona jurídica o entidad sin personalidad (antiguo CIF)."""
    v = limpiar(v)
    m = re.fullmatch(r"([ABCDEFGHJNPQRSUVW])(\d{7})([0-9A-J])", v)
    if not m:
        return _res(False, "CIF", v, error="Formato: letra de entidad + 7 dígitos + control (dígito o letra A-J)")
    letra, num, ctrl = m.groups()
    d, l = control_cif(num)
    if letra in CONTROL_LETRA or num.startswith("00"):
        ok, esperado = ctrl == l, l
    elif letra in CONTROL_NUMERO:
        ok, esperado = ctrl == str(d), str(d)
    else:
        ok, esperado = ctrl in (str(d), l), f"{d} o {l}"
    extra = {"entidad": TIPOS_ENTIDAD.get(letra)}
    prov = PROVINCIAS.get(num[:2])
    if prov and letra not in "NW":
        extra["provincia_origen"] = prov + " (orientativo: según el código, no indica domicilio actual)"
    if not ok:
        extra["error"] = f"Control incorrecto, debería ser {esperado}"
    return _res(ok, "CIF", v, **extra)


def validar_nif(v: str) -> dict:
    """Detecta el tipo de NIF (DNI, NIE, CIF, K/L/M) y lo valida."""
    c = limpiar(v)
    if c.startswith("ES") and len(c) == 11:  # NIF-IVA intracomunitario
        r = validar_nif(c[2:])
        r["nif_iva"] = True
        return r
    if re.fullmatch(r"\d{8}[A-Z]", c):
        return validar_dni(c)
    if c[:1] in ("X", "Y", "Z"):
        return validar_nie(c)
    if c[:1] in ("K", "L", "M"):
        return validar_nif_especial(c)
    if c[:1] in TIPOS_ENTIDAD:
        return validar_cif(c)
    return _res(False, "desconocido", c, error="No parece un NIF español")


def _mod97(s: str) -> int:
    n = "".join(str(int(ch, 36)) for ch in s)
    return int(n) % 97


def validar_ccc(v: str) -> dict:
    """CCC español: entidad(4) oficina(4) DC(2) cuenta(10)."""
    v = limpiar(v)
    if not re.fullmatch(r"\d{20}", v):
        return _res(False, "CCC", v, error="Debe tener 20 dígitos")
    pesos = [1, 2, 4, 8, 5, 10, 9, 7, 3, 6]

    def dc(s):
        r = 11 - sum(int(a) * b for a, b in zip(s, pesos)) % 11
        return {11: 0, 10: 1}.get(r, r)

    esperado = f"{dc('00' + v[:8])}{dc(v[10:])}"
    ok = v[8:10] == esperado
    return _res(ok, "CCC", v, entidad=v[:4], oficina=v[4:8], dc=v[8:10], cuenta=v[10:],
                **({} if ok else {"error": f"Dígitos de control incorrectos, deberían ser {esperado}"}))


def validar_iban(v: str) -> dict:
    v = limpiar(v)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", v):
        return _res(False, "IBAN", v, error="Formato IBAN no válido")
    pais = v[:2]
    if pais in IBAN_LONGITUD and len(v) != IBAN_LONGITUD[pais]:
        return _res(False, "IBAN", v, error=f"Longitud {len(v)}, para {pais} debe ser {IBAN_LONGITUD[pais]}")
    ok = _mod97(v[4:] + v[:4]) == 1
    extra = {"pais": pais, "formateado": " ".join(v[i:i + 4] for i in range(0, len(v), 4))}
    if not ok:
        extra["error"] = "Dígitos de control IBAN incorrectos"
    if pais == "ES":
        ccc = validar_ccc(v[4:])
        extra.update(entidad=v[4:8], oficina=v[8:12], ccc_valido=ccc["valido"])
        if ok and not ccc["valido"]:
            ok, extra["error"] = False, "IBAN correcto pero el CCC interno no lo es"
    return _res(ok, "IBAN", v, **extra)


def iban_desde_ccc(ccc: str) -> str:
    ccc = limpiar(ccc)
    check = 98 - _mod97(ccc + "ES00")
    return f"ES{check:02d}{ccc}"


def validar_codigo_postal(v: str) -> dict:
    v = limpiar(v)
    ok = bool(re.fullmatch(r"\d{5}", v)) and v[:2] in PROVINCIAS and v != "00000"
    return _res(ok, "Código postal", v, **({"provincia": PROVINCIAS[v[:2]]} if ok else {"error": "CP no válido (01000-52999)"}))


def detectar_y_validar(v: str) -> dict:
    c = limpiar(v)
    if re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", c) and not re.fullmatch(r"ES[A-Z0-9]\d{7}[A-Z0-9]", c):
        return validar_iban(c)
    if re.fullmatch(r"\d{20}", c):
        return validar_ccc(c)
    if re.fullmatch(r"\d{5}", c):
        return validar_codigo_postal(c)
    return validar_nif(c)


VALIDADORES = {
    "dni": validar_dni, "nie": validar_nie, "cif": validar_cif, "nif": validar_nif,
    "iban": validar_iban, "ccc": validar_ccc, "cp": validar_codigo_postal, "auto": detectar_y_validar,
}


def _main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("valores", nargs="*")
    p.add_argument("--tipo", default="auto", choices=sorted(VALIDADORES))
    p.add_argument("--json", action="store_true", help="Salida JSON (una línea por valor)")
    a = p.parse_args(argv)
    valores = a.valores or [l.strip() for l in sys.stdin if l.strip()]
    todos_ok = True
    for v in valores:
        if a.tipo == "dni" and re.fullmatch(r"\d{1,8}", limpiar(v)):
            print(f"{int(v):08d}{letra_dni(v)}")
            continue
        r = VALIDADORES[a.tipo](v)
        todos_ok &= r["valido"]
        if a.json:
            print(json.dumps(r, ensure_ascii=False))
        else:
            estado = "✅" if r["valido"] else "❌"
            detalle = r.get("error") or r.get("formateado") or r.get("entidad") or r.get("provincia") or ""
            print(f"{estado} {r['tipo']:<13} {r['valor']:<28} {detalle}")
    return 0 if todos_ok else 1


if __name__ == "__main__":
    sys.exit(_main())
