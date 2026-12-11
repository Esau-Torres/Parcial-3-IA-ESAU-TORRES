# CineIstmo | Análisis comercial

Del 01/10/2026 al 30/11/2026, CineIstmo registró **$72,399.74** entre boletos y dulcería. Las ventas de boletos aportaron 66.9% del ingreso.

## 1. Ingresos por país

| País | Taquilla (USD) | Dulcería (USD) | Total (USD) |
| --- | --- | --- | --- |
| Costa Rica | $11,003.45 | $5,761.29 | $16,764.74 |
| El Salvador | $10,876.70 | $5,822.32 | $16,699.02 |
| Panamá | $9,329.45 | $4,464.00 | $13,793.45 |
| Guatemala | $8,507.85 | $3,511.75 | $12,019.60 |
| Honduras | $7,496.95 | $3,734.84 | $11,231.79 |
| Nicaragua | $1,203.25 | $687.89 | $1,891.14 |
| **Total** | $48,417.65 | $23,982.09 | **$72,399.74** |

Se contaron 3,194 de 3,261 operaciones de boletos. Las 67 anuladas sumaban $921.20 y quedaron fuera del ingreso. Se sumó cada artículo de dulcería una sola vez.

Fuente: `Taquilla.pais, total, estado, id_venta` y `Dulceria.pais, total, id_ticket, id_venta_relacionada`. Se agrega cada hoja por separado. La venta asociada permite verificar el estado sin multiplicar el importe del boleto.

## 2. Las cinco películas con mayor ingreso de taquilla

| Puesto | Película | Ingreso (USD) | % de taquilla |
| --- | --- | --- | --- |
| 1 | Guardianes del Volcán | $13,971.35 | 28.86% |
| 2 | La Última Pupusa | $7,280.80 | 15.04% |
| 3 | Robots de la Selva | $5,553.55 | 11.47% |
| 4 | Misión Cayo Perdido | $4,612.60 | 9.53% |
| 5 | El Grito del Cadejo | $4,210.25 | 8.70% |

Fuente: suma de `Taquilla.total`, con `estado = Completada`, agrupada por `Taquilla.id_pelicula`. El título proviene de `Peliculas.id_pelicula, titulo`.

## 3. Cine con menor ocupación

**CineIstmo Managua** (CI-NI01) vendió 284 boletos y dispone de 900 butacas. El cociente del período es **0.3156 boletos por butaca** (31.56 % según la fórmula de la consigna). Una misma butaca puede venderse en varias funciones. Para medir el porcentaje de asientos ocupados por función haría falta la programación de salas.

| Tres cines con el menor cociente | Boletos | Butacas | Boletos por butaca |
| --- | --- | --- | --- |
| CineIstmo Managua | 284 | 900 | 0.3156 |
| CineIstmo Costa del Este | 885 | 1,700 | 0.5206 |
| CineIstmo Escazú | 875 | 1,600 | 0.5469 |

Fuente: suma de `Taquilla.boletos` completados por `Taquilla.id_cine`, dividida entre `Cines.butacas` de esa sede. Nombre en `Cines.nombre`.

## 4. Días de mayor y menor venta

Por ingreso conjunto acumulado, **domingo** fue el día más fuerte ($15,199.41) y **martes** fue el más bajo ($6,625.06). Si se cuentan solo dólares de taquilla, lidera el viernes con $10,221.45. Al dividir el ingreso conjunto entre las veces que aparece cada día, el domingo conserva el primer lugar y el lunes tiene el promedio más bajo ($776.36).

| Día | Fechas | Boletos | Taquilla | Dulcería | Total | Total por fecha |
| --- | --- | --- | --- | --- | --- | --- |
| Lunes | 9 | 791 | $4,614.55 | $2,372.70 | $6,987.25 | $776.36 |
| Martes | 8 | 760 | $4,404.05 | $2,221.01 | $6,625.06 | $828.13 |
| Miércoles | 8 | 819 | $4,761.80 | $2,372.84 | $7,134.64 | $891.83 |
| Jueves | 9 | 839 | $4,762.60 | $2,580.94 | $7,343.54 | $815.95 |
| Viernes | 9 | 1,722 | $10,221.45 | $4,815.20 | $15,036.65 | $1,670.74 |
| Sábado | 9 | 1,690 | $9,669.25 | $4,403.94 | $14,073.19 | $1,563.69 |
| Domingo | 9 | 1,726 | $9,983.95 | $5,215.46 | $15,199.41 | $1,688.82 |

Fuente: día de la semana de `Taquilla.fecha` y `Dulceria.fecha`, ventas válidas y columnas de ingreso del apartado 1. Los boletos provienen de `Taquilla.boletos`. Las fechas son días calendario del período, incluidos los de ingreso cero.

## 5. Comparación de octubre y noviembre de 2026

| Rubro | Octubre | Noviembre | Diferencia | Variación |
| --- | --- | --- | --- | --- |
| Taquilla | $24,815.00 | $23,602.65 | -$1,212.35 | -4.89 % |
| Dulcería | $12,314.50 | $11,667.59 | -$646.91 | -5.25 % |
| Total | $37,129.50 | $35,270.24 | -$1,859.26 | -5.01 % |

El ingreso conjunto de noviembre bajó $1,859.26 frente a octubre. La variación usa octubre como base. Los totales mensuales incluyen todos los días de cada mes.

Fuente: `Taquilla.fecha, total, estado` y `Dulceria.fecha, total, id_venta_relacionada`, con el mismo criterio del apartado 1.

## 6. Tres recomendaciones para gerencia

1. **Ajustar personal y existencias al fin de semana.** El domingo generó $15,199.41 y el martes generó $6,625.06. Usar el promedio por fecha del apartado 4 para planificar turnos y reposición.

2. **Probar un cambio de horario en CineIstmo Managua.** Su cociente fue el más bajo de las 12 sedes. Registrar funciones y butacas ofrecidas durante la prueba para medir si mejora la asistencia por función (apartado 3).

3. **Probar una combinación de boleto y dulcería en funciones de Guardianes del Volcán.** La película aportó 28.86% de la taquilla. Comparar el gasto de dulcería por boleto en funciones comparables antes de ampliar la promoción (apartados 1 y 2).
