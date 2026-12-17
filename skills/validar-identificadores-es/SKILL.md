---
name: validar-identificadores-es
description: Valida y corrige identificadores españoles con su algoritmo oficial — DNI, NIE, NIF, CIF (NIF de sociedades y entidades), NIF especiales K/L/M, NIF-IVA (ES…), IBAN y CCC bancario, y código postal con su provincia. Calcula letras y dígitos de control, detecta el tipo de entidad (SL, SA, comunidad de propietarios…) y genera IBAN desde CCC. Úsala cuando el usuario pida validar, comprobar, limpiar o generar DNI, NIE, NIF, CIF, IBAN, cuenta bancaria o código postal de España, o cuando limpies datos de clientes/proveedores españoles.
license: MIT
---

# Validar identificadores españoles

**No calcules letras ni dígitos de control "de cabeza"**: ejecuta `scripts/validar.py` (solo stdlib). Los LLM fallan a menudo con el módulo 23 y el módulo 97.

## Uso

```bash
python scripts/validar.py 12345678Z X1234567L B12345674 "ES91 2100 0418 4502 0005 1332" 28013
# ✅ DNI   12345678Z
# ✅ NIE   X1234567L
# ✅ CIF   B12345674   Sociedad de responsabilidad limitada
# ✅ IBAN  ES9121000418450200051332   ES91 2100 0418 4502 0005 1332
# ✅ Código postal 28013   Madrid

python scripts/validar.py --json < clientes.txt      # validación masiva, JSON por línea
python scripts/validar.py --tipo dni 12345678        # calcula la letra → 12345678Z
```

Como librería:

```python
from validar import validar_nif, validar_iban, validar_ccc, iban_desde_ccc, detectar_y_validar
validar_nif("B12345674")   # {'valido': True, 'tipo': 'CIF', 'entidad': 'Sociedad de responsabilidad limitada', ...}
iban_desde_ccc("21000418450200051332")  # 'ES9121000418450200051332'
```

Para validar dentro de una base de datos, ver `references/algoritmos.md` (incluye las funciones en SQL).

## Reglas resumidas
| Identificador | Formato | Control |
|---|---|---|
| DNI | 8 dígitos + letra | `TRWAGMYFPDXBNJZSQVHLCKE`[n mod 23] |
| NIE | X/Y/Z + 7 dígitos + letra | X→0, Y→1, Z→2 y como DNI |
| NIF K/L/M | letra + 7 dígitos + letra | como DNI sobre los 7 dígitos |
| CIF | letra entidad + 7 dígitos + control | suma Luhn-like; dígito (A,B,E,H), letra `JABCDEFGHI` (P,Q,R,S,N,W) o cualquiera |
| CCC | 4+4+2+10 dígitos | pesos 1,2,4,8,5,10,9,7,3,6 mod 11 |
| IBAN ES | ES + 2 + 20 (24 caracteres) | ISO 13616 mod 97 = 1 (+ CCC interno) |
| CP | 5 dígitos, 01–52 | los 2 primeros = provincia INE |

## Buenas prácticas al responder
- Normaliza antes de validar: mayúsculas, sin espacios, guiones ni puntos.
- Un identificador con algoritmo correcto **no implica que exista**: para comprobar que un NIF está dado de alta, usa los servicios de la AEAT (censo/“Comprobación de NIF de terceros”) o VIES para NIF-IVA intracomunitario.
- No generes DNIs "reales" de personas; para datos de prueba, avisa de que son ficticios.
- Datos personales (RGPD/LOPDGDD): no los envíes a servicios externos sin necesidad; esta skill funciona 100 % en local.
