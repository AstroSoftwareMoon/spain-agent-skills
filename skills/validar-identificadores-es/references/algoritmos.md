# Algoritmos y validación en SQL

## DNI / NIE (PostgreSQL)

```sql
CREATE OR REPLACE FUNCTION es_dni_nie_valido(p text) RETURNS boolean
LANGUAGE sql IMMUTABLE AS $$
  WITH n AS (SELECT upper(regexp_replace(p, '[\s\-\.]', '', 'g')) AS v)
  SELECT CASE
    WHEN v ~ '^[0-9]{8}[A-Z]$' THEN
      substr('TRWAGMYFPDXBNJZSQVHLCKE', (substr(v,1,8)::int % 23) + 1, 1) = right(v,1)
    WHEN v ~ '^[XYZ][0-9]{7}[A-Z]$' THEN
      substr('TRWAGMYFPDXBNJZSQVHLCKE',
             ((position(left(v,1) in 'XYZ') - 1 || substr(v,2,7))::int % 23) + 1, 1) = right(v,1)
    ELSE false END
  FROM n
$$;

-- Uso: SELECT nif FROM clientes WHERE NOT es_dni_nie_valido(nif);
```

## DNI / NIE (MySQL 8)

```sql
SELECT nif,
  CASE
    WHEN nif REGEXP '^[0-9]{8}[A-Z]$' THEN
      SUBSTRING('TRWAGMYFPDXBNJZSQVHLCKE', MOD(LEFT(nif,8), 23) + 1, 1) = RIGHT(nif,1)
    WHEN nif REGEXP '^[XYZ][0-9]{7}[A-Z]$' THEN
      SUBSTRING('TRWAGMYFPDXBNJZSQVHLCKE',
        MOD(CONCAT(LOCATE(LEFT(nif,1),'XYZ')-1, SUBSTRING(nif,2,7)), 23) + 1, 1) = RIGHT(nif,1)
    ELSE FALSE END AS valido
FROM clientes;
```

## CIF (NIF de entidades)
1. Toma los 7 dígitos centrales.
2. Suma los dígitos en posiciones pares (2ª, 4ª, 6ª).
3. Para posiciones impares (1ª, 3ª, 5ª, 7ª): multiplica por 2 y suma las cifras del resultado.
4. `control = (10 - (suma % 10)) % 10`.
5. Si el control debe ser letra: `JABCDEFGHI`[control].

## IBAN (mod 97)
Mueve los 4 primeros caracteres al final, sustituye letras por números (A=10 … Z=35) y comprueba que el número módulo 97 = 1. Para generar: `98 - mod97(BBAN + "ES00")`.

## CCC
- DC1 sobre `00` + entidad + oficina; DC2 sobre los 10 dígitos de la cuenta.
- Pesos `1,2,4,8,5,10,9,7,3,6`; `dc = 11 - (suma % 11)`; si 11 → 0, si 10 → 1.

## Entidades bancarias frecuentes (código de 4 dígitos)
0049 Santander · 0182 BBVA · 2100 CaixaBank · 0081 Sabadell · 0128 Bankinter · 2085 Ibercaja · 1465 ING · 0073 Openbank · 3058 Cajamar · 2095 Kutxabank · 2080 Abanca

> Los códigos de entidad cambian con fusiones; para producción usa el registro de entidades del Banco de España.
