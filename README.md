# Práctica de agentes para CineIstmo

El proyecto contiene las dos fichas de agentes, sus comandos y los informes de octubre y noviembre de 2026. Para leer los resultados, abre `reportes/analisis.md` o `reportes/seguridad.md`. Para repetir la práctica, sigue los pasos de abajo.

## 1. Abrir el proyecto en Windows

1. Extrae el ZIP completo. Entra en la carpeta `cineistmo` que contiene `CLAUDE.md`, `requirements.txt` y las carpetas `.claude`, `datos`, `scripts` y `reportes`.
2. Abre PowerShell en esa carpeta. Si ya tienes Python 3.9 o posterior, instala el lector de Excel con el primer comando y abre tu entorno de Claude Code con el segundo.

   ```powershell
   py -m pip install -r requirements.txt
   claude
   ```

3. Si trabajas en la aplicación de escritorio de la clase, selecciona esa misma carpeta como proyecto local y abre una conversación nueva. En la terminal de Claude Code, `/agents` permite comprobar que aparecen `agente-analista` y `agente-seguridad`.

## 2. Ejecutar y revisar los comandos

En la conversación nueva de Claude Code, escribe un comando y espera su respuesta antes de enviar el siguiente.

| Escribe dentro de Claude Code | Qué debes encontrar al terminar |
| --- | --- |
| `/analizar` | Seis respuestas en `reportes/analisis.md`, con fuentes, tablas y tres recomendaciones comerciales. |
| `/seguridad` | Hallazgos con hoja e IDs en `reportes/seguridad.md`, tres medidas urgentes y una nota justificada. |

En esta entrega se ejecutaron los dos generadores de Python sobre el libro reconstruido. La ejecución interactiva de los atajos en una conversación nueva de Claude Code queda pendiente en el entorno de clase. Si necesitas evidenciar el inciso d), puedes mostrar la respuesta de cada atajo y abrir el reporte que acaba de generar.

Para repetir los mismos cálculos directamente desde PowerShell:

```powershell
py scripts/analizar.py
py scripts/seguridad.py
```

## 3. Comprobar los resultados con Excel

| Comprobación | Cómo repetirla | Resultado esperado |
| --- | --- | --- |
| Ingreso de boletos | En Taquilla filtra `estado` por `Completada`. Selecciona los importes visibles de `total` y consulta la suma. | 3,194 operaciones y $48,417.65. |
| Ingreso de dulcería | Suma `Dulceria.total`. Cada fila representa un producto vendido. Sus 3,688 registros se relacionan con ventas de boletos completadas. | $23,982.09. El ingreso de ambas hojas asciende a $72,399.74. |
| Venta con dos productos | Busca `V00001` en Taquilla y en `Dulceria.id_venta_relacionada`. | Un boleto por $13.00 y dos renglones de dulcería por $4.73 y $6.08. El conjunto suma $23.81. |
| Ocupación de Managua | En Taquilla filtra `id_cine = CI-NI01` y `estado = Completada`. Suma `boletos` y divide entre `Cines.butacas` de la sede. | 284 ÷ 900 = 0.3156 boletos por butaca en el bimestre. |
| Secuencia de acceso | En Accesos compara `fecha_hora`, `usuario`, `ip`, `accion` y `resultado` entre L01216 y L01254. | 37 intentos fallidos, un inicio exitoso (L01253) y una exportación (L01254). |
| Referencia de anulaciones | Filtra Taquilla por `id_empleado = E026` y cuenta las operaciones por estado. | 38 anuladas entre 94 operaciones de la cuenta, equivalentes al 40.43 %. |

Si un valor difiere, revisa primero el filtro, la columna y el conteo de filas. Corrige el criterio en la ficha correspondiente y vuelve a ejecutar el comando. Si el criterio cambió en el cálculo, actualiza también el generador asociado. Conserva intactos los archivos de datos.

## 4. Archivos que corresponden a la consigna

| Inciso | Archivos |
| --- | --- |
| a. Preparar el proyecto | `CLAUDE.md` y `datos/`. |
| b. Agente analista | `.claude/agents/agente-analista.md`, `.claude/commands/analizar.md` y `reportes/analisis.md`. |
| c. Agente de seguridad | `.claude/agents/agente-seguridad.md`, `.claude/commands/seguridad.md` y `reportes/seguridad.md`. |
| d. Ejecutar y revisar | Pasos 2 y 3 de esta guía. Los generadores locales están en `scripts/`. |

## Origen del libro

El material entregado como fuente fue `datos/CineIstmo_datos.pdf`, de 461 páginas. `datos/CineIstmo_reconstruido.xlsx` reúne las columnas que el PDF imprimió en páginas contiguas. Se conservaron los IDs, las celdas vacías de las columnas opcionales y las notas que corresponden a cada empleado. El libro incluye la hoja LEEME y seis hojas de registros.

| Hoja | Registros | Páginas del PDF |
| --- | ---: | --- |
| LEEME | Descripción y siete políticas | 1–2 |
| Cines | 12 | 3–4 |
| Peliculas | 14 | 5–6 |
| Taquilla | 3,261 | 7–219 |
| Dulceria | 3,688 | 220–381 |
| Empleados | 54 | 382–387 |
| Accesos | 1,700 | 388–461 |

Se cotejaron los datos del libro con el PDF, fila por fila. Una segunda extracción de los importes permitió comprobar los ingresos por país, por mes y por día, la clasificación de películas y la sede de menor ocupación.
