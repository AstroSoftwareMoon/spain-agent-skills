# Glosario: lenguaje de negocio en español → SQL

| El usuario dice | Interpretación por defecto (dila en voz alta) |
|---|---|
| facturación, ventas, ingresos | `SUM(base_imponible)` de facturas emitidas no anuladas |
| facturación con IVA, total facturado | `SUM(total)` |
| gasto, compras | facturas recibidas / de proveedores |
| clientes activos | con al menos una factura/pedido en los últimos 12 meses |
| clientes nuevos | `fecha_alta` (o primera compra) dentro del periodo |
| ticket medio | `SUM(importe) / COUNT(DISTINCT pedido_id)` |
| morosos, impagados | facturas con `fecha_vencimiento < CURRENT_DATE` y pendiente > 0 |
| pendiente de cobro | `total - COALESCE(cobrado, 0)` |
| este mes / mes pasado | `date_trunc('month', CURRENT_DATE)` / mes anterior completo |
| este trimestre, el 2T | trimestre natural (ver calendario fiscal) |
| en lo que va de año (YTD) | `>= date_trunc('year', CURRENT_DATE)` |
| interanual | mismo periodo del año anterior |
| autónomos | clientes con NIF de persona física (DNI/NIE) |
| empresas, sociedades | NIF que empieza por letra de entidad (A, B, …) |
| SL / SA | NIF que empieza por B / A |
| plantilla, empleados | tabla de personal / nóminas |
| alta / baja | `fecha_alta` / `fecha_baja IS NOT NULL` |
| peninsulares | excluir CP 07 (Baleares), 35/38 (Canarias), 51/52 (Ceuta/Melilla) |
| Canarias | CP que empieza por 35 o 38 (IGIC en lugar de IVA) |

## Más ejemplos

**Clientes con NIF de sociedad limitada que no compran desde hace 6 meses (MySQL)**
```sql
SELECT c.razon_social, c.nif, MAX(p.fecha) AS ultima_compra
FROM clientes c
LEFT JOIN pedidos p ON p.cliente_id = c.id
WHERE c.nif LIKE 'B%'
GROUP BY c.id, c.razon_social, c.nif
HAVING MAX(p.fecha) < CURRENT_DATE - INTERVAL 6 MONTH OR MAX(p.fecha) IS NULL;
```

**Buscar "Jose Garcia" sin importar tildes (PostgreSQL)**
```sql
SELECT * FROM clientes
WHERE unaccent(lower(nombre || ' ' || apellido1)) LIKE unaccent(lower('%José García%'));
```

**Resumen para el modelo 303 del 1T (IVA repercutido por tipo)**
```sql
SELECT tipo_iva,
       SUM(base_imponible) AS base,
       SUM(cuota_iva)      AS cuota
FROM facturas
WHERE fecha_expedicion >= DATE '2026-01-01' AND fecha_expedicion < DATE '2026-04-01'
  AND estado <> 'anulada'
GROUP BY tipo_iva
ORDER BY tipo_iva DESC;
```

**Modelo 347: terceros con operaciones > 3.005,06 € en el año**
```sql
SELECT nif, razon_social, SUM(total) AS total_anual
FROM facturas
WHERE fecha_expedicion >= DATE '2026-01-01' AND fecha_expedicion < DATE '2027-01-01'
GROUP BY nif, razon_social
HAVING SUM(total) > 3005.06
ORDER BY total_anual DESC;
```

**Ventas mensuales con nombre del mes en español (PostgreSQL)**
```sql
SET lc_time = 'es_ES.UTF-8';
SELECT to_char(date_trunc('month', fecha), 'TMMonth YYYY') AS mes,
       SUM(base_imponible) AS ventas
FROM facturas
GROUP BY date_trunc('month', fecha)
ORDER BY date_trunc('month', fecha);
```
