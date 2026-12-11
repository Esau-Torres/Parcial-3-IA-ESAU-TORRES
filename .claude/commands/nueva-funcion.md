---
description: Ejecuta el flujo planificador → backend → frontend → seguridad → QA para una función nueva del Panel de CineIstmo.
---

Orquesta una función nueva del Panel de CineIstmo con el equipo de agentes del proyecto. Ejecuta los pasos en este orden estricto y no avances al siguiente hasta que el anterior haya terminado. No hagas commits, push ni ninguna configuración de GitHub.

1. **Planificación.** Invoca al subagente `agente-planificador`. Pídele que lea `CLAUDE.md`, la hoja LEEME y las fichas de los agentes, divida la función en tareas pequeñas y asigne cada tarea a `agente-backend`, `agente-frontend`, `agente-seguridad` o `agente-qa`, con archivos permitidos, dependencias y criterios de aceptación. No debe programar ni modificar archivos.

2. **Backend.** Invoca al subagente `agente-backend` con el plan aprobado. Debe leer el Excel local, calcular las cifras oficiales, generar el archivo de datos que consumirá el panel y comprobar que los totales y los desgloses coincidan con `reportes/analisis.md` y `reportes/seguridad.md`. Solo puede tocar archivos de backend.

3. **Frontend.** Invoca al subagente `agente-frontend` con el archivo de datos del backend. Debe construir las pantallas, tablas y gráficos en el navegador, consumir los valores precalculados y no hacer cálculos oficiales. No debe mostrar nombres completos, usuarios, tarjetas, referencias de pago ni contraseñas.

4. **Seguridad.** Invoca al subagente `agente-seguridad` en modo revisión de cambios. Debe revisar únicamente los archivos nuevos o modificados por backend y frontend, comprobar que no se expongan datos sensibles, que no haya llamadas de red ni dependencias externas innecesarias y que no se alteren los datos ni los reportes. No debe modificar código ajeno al alcance de seguridad.

5. **QA.** Invoca al subagente `agente-qa`. Debe probar el panel, comparar todas las cifras con `reportes/analisis.md`, contrastar las alertas con `reportes/seguridad.md`, revisar la privacidad y entregar una tabla de comprobaciones con APROBADO o FALLÓ y una nota del 1 al 10. No debe modificar nada.

6. **Ciclo de corrección.** Si `agente-qa` marca FALLÓ o una nota menor que 9, pide al agente correspondiente que corrija el problema señalado y vuelve a ejecutar `agente-seguridad` sobre los cambios y `agente-qa` sobre el panel completo. Repite el ciclo hasta que QA apruebe las comprobaciones.

7. **Resumen final.** Al terminar, muestra un resumen con:
   - **Qué se hizo:** archivos creados o modificados y función entregada.
   - **Qué encontraron seguridad y QA:** hallazgos, comprobaciones aprobadas y fallidas, y nota de QA.
   - **Qué falta por arreglar:** pendientes concretos o «Nada pendiente» si todo quedó aprobado.
   - Cómo abrir el panel en el navegador y la ruta del archivo de datos.
