# CineIstmo | Revisión de seguridad

Octubre y noviembre de 2026. Revisión de los registros ficticios y de las siete políticas de la hoja LEEME.

## Hallazgos

| N.º | Hallazgo | Hoja e ID de los registros | Gravedad | Qué podría pasar | Qué se recomienda |
| --- | --- | --- | --- | --- | --- |
| 1 | 37 intentos fallidos en una secuencia repetida. | Accesos L01216–L01252 | Alta | Alguien pudo intentar adivinar una clave. | Aplicar límites a intentos consecutivos y avisar al responsable de la cuenta. |
| 2 | 39 eventos desde una dirección fuera del rango interno observado, con 2 operaciones exitosas y 1 exportación exitosa. | Accesos L01216–L01254. Éxitos L01253–L01254 | Alta | Una sesión ajena pudo obtener información de personal y de ventas. | Revisar la sesión, el destino de la exportación y quién la autorizó. |
| 3 | Cuenta con baja el 15/10/2026. Después de esa fecha figuran 9 accesos exitosos y 9 ventas. | Empleados E017. Accesos L00471, L00493, L00701, L00861, L00935, L00968, L01192, L01211, L01557. Taquilla V00895, V00960, V01389, V01677, V01805, V01869, V02293, V02309, V02919 | Alta | Se pueden registrar operaciones bajo una identidad que ya no trabaja en la empresa. | Desactivar la cuenta, cerrar sesiones y conciliar las ventas posteriores a la baja. |
| 4 | 7 ventas en ventanilla fuera del horario de la sede. | Taquilla V01418, V01495, V01533, V01986, V02215, V02548, V02729. Empleados E008. Cines CI-GT02 | Media | Podrían registrarse cobros sin supervisión del turno. | Conciliar las ventas con caja y comprobar el reloj local y el cierre del punto de venta. |
| 5 | 12 ventas con descuentos por encima de la regla aplicable. El mayor fue de 100 %. 12 exceden el máximo absoluto de 50 %. Precio antes del descuento $468.00. Importe registrado $0.00. | Taquilla V00297, V00537, V00584, V00706, V00989, V01518, V01653, V02274, V02599, V02647, V03137, V03183. Empleados E039 | Alta | Se pueden entregar boletos por debajo del precio autorizado. | Aplicar el tope absoluto en todos los canales y registrar al supervisor que aprueba una excepción al 20 %. |
| 6 | 67 anuladas de 3,261 operaciones (2.05%). En CI-HN01, 39 de 325 (12.00%). La cuenta E026 anuló 38 de sus 94 operaciones (40.43%). | Empleados E026. Taquilla (ejemplos) V00559, V00596, V00613, V00647, V00734 | Alta | La concentración puede ocultar diferencias de caja o un problema en el proceso de devolución. | Revisar comprobantes, motivos y devoluciones de esa cuenta frente al cierre de caja. |
| 7 | 3 cambios de precio realizados por cuentas sin nivel admin. | Accesos L00936, L01133, L01563. Empleados E035 | Alta | Un rol operativo puede alterar el tarifario o extraer información. | Reservar la acción al nivel admin y revisar las operaciones afectadas. |
| 8 | 15 pagos incluyen un número de tarjeta de prueba completo. | Taquilla V00975, V01341, V01662, V01708, V01755, V01772, V02193, V02228, V02356, V02789, V02799, V03033, V03050, V03140, V03151 | Alta | Quien consulte los datos podría leer la referencia completa. | Sustituir la referencia por un identificador de pago y mostrar solo un valor enmascarado. |
| 9 | Clave visible en las notas de 1 ficha de personal. | Empleados E046 | Alta | Quien lea la ficha podría usar las credenciales de la cuenta. | Rotar la clave, revocar sesiones y retirar la copia expuesta del sistema operativo de la empresa ficticia. |
| 10 | Las notas documentan que se comparte una cuenta con personal de otro turno. | Empleados E002 | Media | El historial deja de identificar a quien ejecutó cada acción. | Asignar cuentas individuales y revisar el acceso del turno de noche. |

## Exportación de datos y permisos

Hubo 19 exportaciones exitosas y 0 correspondieron a cuentas sin nivel admin. El nivel de acceso permite comprobar el permiso. La identidad de quien realmente usó la cuenta requiere otra evidencia.

El 14/11/2026 la cuenta E046 registró 37 fallos desde el mismo origen. El acceso exitoso de las 02:27:12 (L01253) precedió a la exportación de las 02:31:40 (L01254). Accesos.detalle identifica las hojas Empleados y Taquilla. La secuencia es compatible con un uso indebido.

## Cómo se comprobó

Se comparó Accesos.usuario con Empleados.usuario y nivel_acceso. El estado y la fecha de baja de Empleados se cruzaron con Accesos.fecha_hora, resultado y Taquilla.fecha, id_empleado. Una acción posterior a la baja cuenta desde el día siguiente porque la ficha no indica la hora.

La búsqueda de fallos agrupa Accesos.accion, resultado, fecha_hora, usuario e ip. Cinco intentos en quince minutos es el criterio de revisión de esta práctica. Las IP habituales del archivo pertenecen a 10.0.0.0/8. Se usa ese patrón porque LEEME no proporciona un inventario oficial de redes autorizadas.

Para ventas se compararon Taquilla.canal, hora, descuento_pct e id_empleado con Cines.hora_apertura, hora_cierre y Empleados.nivel_acceso. El importe previo al descuento surge de Taquilla.boletos × precio_unitario. Los importes cobrados proceden de Taquilla.total.

La tasa de anulaciones divide el conteo de Taquilla.estado = Anulada entre todas las operaciones del mismo grupo. Se contrastó con la referencia aproximada de 1 % de LEEME. La concentración justifica revisar comprobantes antes de atribuir fraude.

Los IDs de pago proceden de Taquilla.id_venta, metodo_pago y referencia_pago. Las comprobaciones sobre claves y cuentas compartidas se hicieron en Empleados.notas. Los IDs de eventos proceden de Accesos.id_registro. Los rangos incluyen ambos extremos.

## Tres acciones urgentes

1. **Contener la sesión administrativa sospechosa.** Cerrar las sesiones de la cuenta implicada, rotar su clave, habilitar un segundo factor y conservar el registro de la exportación para determinar su alcance.

2. **Corregir los permisos y las bajas.** Desactivar la cuenta que siguió operando tras su baja, revisar sus ventas y exigir nivel admin en cada cambio de precio o exportación.

3. **Retirar los datos sensibles expuestos.** Restringir el acceso a los registros afectados, sustituir las referencias completas y eliminar las claves en texto visible en el sistema de la empresa. Conservar la fuente original de la práctica.

## Nota de seguridad

**3/10**, donde 10 representa mayor cumplimiento. Se parte de 10 y se descuenta un punto por cada política de LEEME con evidencia de incumplimiento o desviación. Se descontaron 7 puntos por las políticas 1, 2, 3, 4, 5, 6, 7. La política 7 se valora por el exceso y la concentración de anulaciones. Varias señales de la misma política descuentan una sola vez. Es una escala académica.
