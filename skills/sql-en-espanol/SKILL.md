---
name: sql-en-espanol
description: Convierte preguntas en español a SQL correcto (text-to-SQL / NL2SQL) y explica consultas en español. Resuelve lo que suele fallar con datos españoles — tildes y eñes en búsquedas y ordenación, fechas DD/MM/AAAA, decimales con coma, trimestres fiscales (modelo 303/130), IVA/IRPF, NIF, dos apellidos, provincias y comunidades autónomas con códigos INE. Úsala cuando el usuario pida una consulta SQL en español, "sácame / dame / cuántos / listado de…" sobre una base de datos, o trabaje con tablas o columnas con nombres en español (clientes, facturas, pedidos, importe, fecha_alta…) en PostgreSQL, MySQL/MariaDB, SQL Server, SQLite u Oracle. También enseña SQL a hispanohablantes y traduce entre AstroSQL (SQL con palabras clave en español, de AstroDB) y MariaDB/MySQL.
license: MIT
---

# SQL en español

Dos usos:
- **Text-to-SQL**: el usuario pregunta en español y quiere la consulta (secciones de abajo).
- **Enseñar SQL / AstroSQL**: con estudiantes, o al traducir entre [AstroSQL](https://github.com/AstroSoftwareMoon/AstroDB) (palabras clave en español: `SELECCIONAR … DE … DONDE`) y MariaDB/MySQL. Diccionario y reglas en `references/astrosql.md`. Muestra primero la versión en español y luego el equivalente en MariaDB.

## Flujo
1. **Identifica el dialecto** (pregúntalo o infiérelo de la conexión/ORM). Si no se sabe, escribe PostgreSQL y comenta las diferencias clave.
2. **Mira el esquema real** antes de escribir (`\d tabla`, `information_schema.columns`, `SHOW CREATE TABLE`). No inventes columnas; si faltan, dilo.
3. **Traduce la intención** con el glosario de `references/glosario.md` ("facturación" = suma de bases imponibles, "clientes activos", "este trimestre"…).
4. Escribe SQL legible: alias en español si el esquema está en español, CTEs con nombre (`WITH ventas_mensuales AS …`), y un comentario `--` por bloque no trivial.
5. **Explica la consulta en español** en 2-4 viñetas y señala supuestos (p. ej. "considero facturación sin IVA").
6. Para consultas que modifican datos (`UPDATE`/`DELETE`), muestra primero el `SELECT` equivalente y propone transacción.

## Trampas con datos españoles (aplícalas siempre)

### Tildes, eñes y mayúsculas
- Búsqueda insensible a tildes:
  - PostgreSQL: `CREATE EXTENSION IF NOT EXISTS unaccent;` → `WHERE unaccent(lower(nombre)) LIKE unaccent(lower('%jose%'))`. Para ordenar: `ORDER BY nombre COLLATE "es-ES-x-icu"` (o `"es_ES.utf8"`).
  - MySQL 8: `COLLATE utf8mb4_0900_ai_ci` (ai = accent-insensitive) o `utf8mb4_es_0900_ai_ci` para orden español (ñ después de n).
  - SQL Server: `COLLATE Modern_Spanish_CI_AI`.
  - SQLite: no tiene; normaliza en una columna auxiliar o en la aplicación.
- La **ñ** no es una n: `peña` ≠ `pena`. Con collations `_ai_` de MySQL, ojo, `ñ` sí se distingue en `utf8mb4_es_0900_ai_ci` pero no en `utf8mb4_0900_ai_ci`.

### Fechas y números
- El usuario dice `05/03/2026` → es **5 de marzo** (DD/MM/AAAA), nunca 3 de mayo. En SQL usa siempre literal ISO `'2026-03-05'`.
- Rangos de fechas semiabiertos: `fecha >= '2026-01-01' AND fecha < '2026-04-01'` (evita `BETWEEN` con timestamps).
- Formato de salida español: PostgreSQL `to_char(fecha,'DD/MM/YYYY')`, `to_char(importe,'FM999G999G990D00')` con `lc_numeric='es_ES'`; MySQL `DATE_FORMAT(fecha,'%d/%m/%Y')`, `FORMAT(importe,2,'es_ES')`; SQL Server `FORMAT(importe,'N2','es-ES')`.
- Importes que llegan como texto `'1.234,56'` → `REPLACE(REPLACE(x,'.',''),',','.')::numeric`.
- Dinero en `NUMERIC(12,2)`/`DECIMAL`, nunca `FLOAT`.
- Meses y días en español: PostgreSQL `to_char(fecha,'TMMonth')` con `lc_time='es_ES.UTF-8'`; MySQL `SET lc_time_names='es_ES'; MONTHNAME(fecha)`.

### Calendario fiscal
- Trimestres (IVA modelo 303, IRPF 130/111/115): 1T ene–mar, 2T abr–jun, 3T jul–sep, 4T oct–dic. Plazos: 1–20 de abril, julio y octubre; 4T hasta el 30 de enero.
- "Este año fiscal" = año natural (salvo que la empresa diga otra cosa).
- Modelo 347 (operaciones con terceros > 3.005,06 € anuales): `GROUP BY nif HAVING SUM(total_con_iva) > 3005.06`.

### Impuestos
- IVA 21 % general, 10 % reducido, 4 % superreducido; Canarias IGIC (7 % general), Ceuta/Melilla IPSI.
- `total = base + cuota_iva - retencion_irpf (+ recargo_equivalencia)`. "Facturación" normalmente = **base imponible** (sin IVA): indícalo.
- Retención IRPF profesionales 15 % (7 % nuevos autónomos los 3 primeros años).

### Personas y territorio
- Nombre completo español: `nombre || ' ' || apellido1 || COALESCE(' ' || apellido2, '')`. Ordenar por `apellido1, apellido2, nombre`.
- NIF: normaliza con `upper(replace(replace(nif,'-',''),' ',''))`. Validación SQL en la skill `validar-documentos-es` (`references/algoritmos.md`).
- Provincia desde el código postal: `LEFT(cp, 2)` = código INE de provincia. Tablas maestras listas en `references/datos_maestros_es.sql` (CCAA, 52 provincias, tipos de IVA).
- Teléfonos: guarda en E.164 (`+34…`); móviles empiezan por 6 o 7, fijos por 8 o 9.

## Ejemplo

> "Dame la facturación por comunidad autónoma del 3T de 2026, de mayor a menor"

```sql
-- Facturación (base imponible, sin IVA) por CCAA del tercer trimestre de 2026
SELECT ca.nombre                      AS comunidad_autonoma,
       SUM(f.base_imponible)          AS facturacion,
       COUNT(*)                       AS num_facturas
FROM facturas f
JOIN clientes c              ON c.id = f.cliente_id
JOIN provincias p            ON p.codigo_ine = LEFT(c.codigo_postal, 2)
JOIN comunidades_autonomas ca ON ca.codigo_ine = p.codigo_ccaa
WHERE f.fecha_expedicion >= DATE '2026-07-01'
  AND f.fecha_expedicion <  DATE '2026-10-01'
  AND f.estado <> 'anulada'
GROUP BY ca.nombre
ORDER BY facturacion DESC;
```
- Uso la base imponible (sin IVA) como "facturación".
- Excluyo facturas anuladas; las rectificativas restan si su base es negativa.
- La CCAA se deduce del código postal del cliente.

Más ejemplos y glosario de términos de negocio: `references/glosario.md`.
