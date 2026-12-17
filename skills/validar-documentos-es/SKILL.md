---
name: validar-documentos-es
description: Validar DNI, NIE, CIF e IBAN español con los algoritmos reales de dígito de control. Usar cuando haya que comprobar si un documento o cuenta bancaria española es válida, generar datos de prueba o explicar por qué un número no valida.
---

# Validar documentos españoles

Nunca inventes la letra de un DNI ni des por válido un número sin calcular el control.

## DNI
8 dígitos + letra. Letra = `"TRWAGMYFPDXBNJZSQVHLCKE"[numero % 23]`.
Ejemplo: 12345678 → 12345678 % 23 = 14 → `Z`. DNI válido: `12345678Z`.

## NIE
Empieza por X, Y o Z. Sustituye la letra inicial por 0, 1 o 2, y aplica el mismo cálculo del DNI sobre los 8 dígitos resultantes.
Ejemplo: `X1234567` → `01234567` % 23 = 19 → `L`. NIE válido: `X1234567L`.

## CIF
Letra inicial + 7 dígitos + carácter de control (dígito o letra según la letra inicial).
1. Dígitos en posición par (2.º, 4.º, 6.º): se suman tal cual.
2. Dígitos en posición impar (1.º, 3.º, 5.º, 7.º): se multiplican por 2 y se suman las cifras del resultado.
3. Control = `(10 - (suma_total % 10)) % 10`.
4. Si la letra inicial está en `ABEH`, el control es ese dígito. Si está en `KPQS`, es la letra `"JABCDEFGHI"[control]`. En el resto puede ser cualquiera de los dos.

## IBAN español
`ES` + 2 dígitos de control + 20 dígitos de cuenta (24 caracteres en total).
Validación mod-97: mueve los 4 primeros caracteres al final, convierte letras a números (A=10 … Z=35) y el resto de dividir entre 97 debe ser 1.
Para generar los dígitos de control: pon `ES00`, calcula el mod-97 igual y control = `98 - resto`, con dos cifras.

## Reglas
- Normaliza antes de validar: quita espacios y guiones, pasa a mayúsculas.
- Un número que valida solo tiene el formato correcto; no prueba que exista ni que pertenezca a nadie.
- Para datos de prueba usa siempre números generados con estos algoritmos, nunca documentos reales.
