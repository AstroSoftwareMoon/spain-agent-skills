---
name: sql-en-espanol
description: Enseñar bases de datos y traducir consultas entre SQL en español (AstroSQL) y MariaDB/MySQL. Usar con estudiantes hispanohablantes que aprenden SQL, o al convertir consultas entre ambos lenguajes.
---

# SQL en español (AstroSQL ↔ MariaDB)

AstroSQL es el lenguaje de [AstroDB](https://github.com/AstroSoftwareMoon/AstroDB): SQL con las palabras clave en español, pensado para aprender. Al enseñar, muestra siempre las dos versiones: primero en español para entender, después el equivalente en MariaDB/MySQL.

## Diccionario básico

| AstroSQL | MariaDB/MySQL |
|---|---|
| SELECCIONAR | SELECT |
| DE | FROM |
| DONDE | WHERE |
| INSERTAR EN … VALORES | INSERT INTO … VALUES |
| ACTUALIZAR … ESTABLECER | UPDATE … SET |
| ELIMINAR DE | DELETE FROM |
| CREAR TABLA | CREATE TABLE |
| CLAVE PRIMARIA | PRIMARY KEY |
| NO NULO | NOT NULL |
| AUTO_INCREMENTO | AUTO_INCREMENT |
| CONTAR / SUMAR / PROMEDIO | COUNT / SUM / AVG |
| AGRUPAR POR / TENIENDO | GROUP BY / HAVING |
| ORDENAR POR | ORDER BY |
| UNIR … EN | JOIN … ON |
| PARECE | LIKE |
| ES NULO | IS NULL |
| COMO | AS |
| ENTERO / CADENA(n) / TEXTO | INT / VARCHAR(n) / TEXT |
| BOOLEANO / FECHA | BOOLEAN / DATE |

## Reglas al traducir
- Los nombres de tablas y columnas no se traducen; solo las palabras clave y los tipos.
- Las palabras clave ignoran mayúsculas y tildes: `DÓNDE` = `donde` = `DONDE`.
- DESC/ASC se quedan igual en ambos.
- Si una construcción no tiene equivalente directo, dilo en vez de inventar sintaxis.

## Al enseñar
- Explica el concepto en español llano antes de mostrar código.
- Un ejemplo pequeño con datos reales (clientes, productos) vale más que la definición.
- Termina cada explicación con la misma consulta en MariaDB, para que el salto al SQL «de verdad» sea solo cambiar palabras.
