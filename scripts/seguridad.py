"""Auditoría local de solo lectura. Publica únicamente IDs y agregados."""
from collections import defaultdict
from datetime import timedelta
from ipaddress import ip_address, ip_network
import re

from comun import fecha, guardar, hora, importe, leer, tabla, usd

RED_OBSERVADA = ip_network("10.0.0.0/8")


def ids(filas, campo):
    # Los intervalos solo se forman cuando todos los números intermedios están presentes.
    valores = sorted({r[campo] for r in filas if r.get(campo)})
    tramos = []
    for valor in valores:
        if tramos and tramos[-1][1][0] == valor[0] and int(tramos[-1][1][1:])+1 == int(valor[1:]):
            tramos[-1][1] = valor
        else:
            tramos.append([valor, valor])
    return ", ".join(a if a == b else f"{a}–{b}" for a,b in tramos) or "Ninguno"


def fallos_repetidos(eventos):
    """Marca los intentos de grupos de al menos 5 en 15 minutos por cuenta e IP."""
    series = defaultdict(list)
    for r in eventos:
        if r["accion"] == "inicio_sesion" and r["resultado"] == "Fallido":
            series[r["usuario"], r["ip"]].append(r)
    indices = set()
    for serie in series.values():
        orden = sorted(serie, key=lambda r: r["fecha_hora"])
        inicio = 0
        for fin, intento in enumerate(orden):
            while intento["fecha_hora"]-orden[inicio]["fecha_hora"] > timedelta(minutes=15):
                inicio += 1
            if fin-inicio+1 >= 5:
                indices.update(r["id_registro"] for r in orden[inicio:fin+1])
    return [r for r in eventos if r["id_registro"] in indices]


def seguridad():
    data = leer("Taquilla", "Accesos", "Empleados", "Cines")
    ventas, log, personal = (data[h] for h in ("Taquilla", "Accesos", "Empleados"))
    cines = {r["id_cine"]: r for r in data["Cines"]}
    empleados = {r["id_empleado"]: r for r in personal}
    cuentas = {r["usuario"]: r for r in personal}
    por_politica = set()
    hallazgos = []

    def agregar(titulo, evidencia, gravedad, impacto, medida, politica=None):
        hallazgos.append([len(hallazgos)+1, titulo, evidencia, gravedad, impacto, medida])
        if politica:
            por_politica.add(politica)

    repetidos = fallos_repetidos(log)
    externos = [r for r in log if ip_address(r["ip"]) not in RED_OBSERVADA]
    exitos_fuera = [r for r in externos if r["resultado"] == "Exitoso"]
    exp_fuera = [r for r in exitos_fuera if r["accion"] == "exportar_datos"]
    if repetidos:
        agregar(f"{len(repetidos)} intentos fallidos en una secuencia repetida.",
                "Accesos " + ids(repetidos, "id_registro"), "Alta", "Alguien pudo intentar adivinar una clave.",
                "Aplicar límites a intentos consecutivos y avisar al responsable de la cuenta.")
    if externos:
        agregar(f"{len(externos)} eventos desde una dirección fuera del rango interno observado, con "
                f"{len(exitos_fuera)} operaciones exitosas y {len(exp_fuera)} exportación exitosa.",
                "Accesos " + ids(externos, "id_registro") + ". Éxitos " + ids(exitos_fuera, "id_registro"),
                "Alta", "Una sesión ajena pudo obtener información de personal y de ventas.",
                "Revisar la sesión, el destino de la exportación y quién la autorizó.")

    for e in personal:
        if e["estado"] != "Inactivo" or not e["fecha_baja"]:
            continue
        baja = fecha(e["fecha_baja"])
        posteriores = [r for r in log if r["usuario"] == e["usuario"] and r["resultado"] == "Exitoso" and fecha(r["fecha_hora"]) > baja]
        trans = [r for r in ventas if r["id_empleado"] == e["id_empleado"] and fecha(r["fecha"]) > baja]
        if posteriores or trans:
            agregar(f"Cuenta con baja el {baja:%d/%m/%Y}. Después de esa fecha figuran {len(posteriores)} accesos exitosos y {len(trans)} ventas.",
                    f"Empleados {e['id_empleado']}. Accesos {ids(posteriores,'id_registro')}. Taquilla {ids(trans,'id_venta')}",
                    "Alta", "Se pueden registrar operaciones bajo una identidad que ya no trabaja en la empresa.",
                    "Desactivar la cuenta, cerrar sesiones y conciliar las ventas posteriores a la baja.", 4)

    fuera_hora = []
    descuentos = []
    for r in ventas:
        c = cines[r["id_cine"]]
        fisica = r["canal"] == "Taquilla"
        if fisica and not hora(c["hora_apertura"]) <= hora(r["hora"]) <= hora(c["hora_cierre"]):
            fuera_hora.append(r)
        nivel = empleados.get(r["id_empleado"], {}).get("nivel_acceso")
        if r["descuento_pct"] > 50 or (fisica and nivel=="basico" and r["descuento_pct"]>20):
            descuentos.append(r)
    if fuera_hora:
        agregar(f"{len(fuera_hora)} ventas en ventanilla fuera del horario de la sede.",
                f"Taquilla {ids(fuera_hora,'id_venta')}. Empleados {ids(fuera_hora,'id_empleado')}. Cines "
                + ", ".join(sorted({r['id_cine'] for r in fuera_hora})),
                "Media", "Podrían registrarse cobros sin supervisión del turno.",
                "Conciliar las ventas con caja y comprobar el reloj local y el cierre del punto de venta.", 1)
    if descuentos:
        mayores50 = sum(r["descuento_pct"] > 50 for r in descuentos)
        nominal = sum(importe(r["precio_unitario"])*r["boletos"] for r in descuentos)
        cobrado = sum(importe(r["total"]) for r in descuentos)
        agregar(f"{len(descuentos)} ventas con descuentos por encima de la regla aplicable. El mayor fue de {max(r['descuento_pct'] for r in descuentos)} %. {mayores50} exceden el máximo absoluto de 50 %. "
                f"Precio antes del descuento {usd(nominal)}. Importe registrado {usd(cobrado)}.",
                f"Taquilla {ids(descuentos,'id_venta')}. Empleados {ids(descuentos,'id_empleado')}",
                "Alta", "Se pueden entregar boletos por debajo del precio autorizado.",
                "Aplicar el tope absoluto en todos los canales y registrar al supervisor que aprueba una excepción al 20 %.", 2)

    por_cajero = defaultdict(list)
    for r in ventas:
        if r["id_empleado"]:
            por_cajero[r["id_empleado"]].append(r)
    anuladas = [r for r in ventas if r["estado"] == "Anulada"]
    def tasa(grupo):
        return sum(r["estado"] == "Anulada" for r in grupo)/len(grupo)
    clave, grupo = max(por_cajero.items(), key=lambda item: sum(r["estado"]=="Anulada" for r in item[1]))
    focos = [r for r in grupo if r["estado"]=="Anulada"]
    if len(anuladas)/len(ventas) > .01 and focos:
        sede = empleados[clave]["id_cine"]
        grupo_sede = [r for r in ventas if r["id_cine"]==sede]
        agregar(f"{len(anuladas)} anuladas de {len(ventas):,} operaciones ({tasa(ventas):.2%}). "
                f"En {sede}, {sum(r['estado']=='Anulada' for r in grupo_sede)} de {len(grupo_sede)} ({tasa(grupo_sede):.2%}). "
                f"La cuenta {clave} anuló {len(focos)} de sus {len(grupo)} operaciones ({tasa(grupo):.2%}).",
                f"Empleados {clave}. Taquilla (ejemplos) {ids(focos[:5],'id_venta')}",
                "Alta", "La concentración puede ocultar diferencias de caja o un problema en el proceso de devolución.",
                "Revisar comprobantes, motivos y devoluciones de esa cuenta frente al cierre de caja.", 7)

    privilegiados = [r for r in log if r["accion"] in {"cambiar_precio","exportar_datos"} and r["resultado"] == "Exitoso"]
    sin_permiso = [r for r in privilegiados if cuentas[r["usuario"]]["nivel_acceso"] != "admin"]
    for accion, etiqueta in (("cambiar_precio","cambios de precio"),("exportar_datos","exportaciones")):
        casos = [r for r in sin_permiso if r["accion"] == accion]
        if casos:
            agregar(f"{len(casos)} {etiqueta} realizados por cuentas sin nivel admin.",
                    f"Accesos {ids(casos,'id_registro')}. Empleados " + ids([cuentas[r['usuario']] for r in casos],'id_empleado'),
                    "Alta", "Un rol operativo puede alterar el tarifario o extraer información.",
                    "Reservar la acción al nivel admin y revisar las operaciones afectadas.", 3)

    tarjetas = [r for r in ventas if r["metodo_pago"] == "Tarjeta" and
                re.fullmatch(r"(?:[0-9][ -]?){12,18}[0-9]", str(r["referencia_pago"]).strip())]
    if tarjetas:
        agregar(f"{len(tarjetas)} pagos incluyen un número de tarjeta de prueba completo.",
                "Taquilla "+ids(tarjetas,"id_venta"), "Alta", "Quien consulte los datos podría leer la referencia completa.",
                "Sustituir la referencia por un identificador de pago y mostrar solo un valor enmascarado.", 5)
    claves = [r for r in personal if re.search(r"(?i)(clave|contraseña|password).*?[:=]\s*\S+", r["notas"] or "")]
    if claves:
        agregar(f"Clave visible en las notas de {len(claves)} ficha de personal.",
                "Empleados "+ids(claves,"id_empleado"), "Alta", "Quien lea la ficha podría usar las credenciales de la cuenta.",
                "Rotar la clave, revocar sesiones y retirar la copia expuesta del sistema operativo de la empresa ficticia.", 5)
    compartidas = [r for r in personal if re.search(r"(?i)compar(te|tid[oa]).*usuario|usuario.*compartid", r["notas"] or "")]
    if compartidas:
        agregar("Las notas documentan que se comparte una cuenta con personal de otro turno.",
                "Empleados "+ids(compartidas,"id_empleado"), "Media", "El historial deja de identificar a quien ejecutó cada acción.",
                "Asignar cuentas individuales y revisar el acceso del turno de noche.", 6)

    exportaciones = [r for r in privilegiados if r["accion"] == "exportar_datos"]
    export_no_admin = [r for r in sin_permiso if r["accion"] == "exportar_datos"]
    tab = tabla(["N.º","Hallazgo","Hoja e ID de los registros","Gravedad","Qué podría pasar","Qué se recomienda"], hallazgos)
    controles = [
        "Se comparó Accesos.usuario con Empleados.usuario y nivel_acceso. El estado y la fecha de baja de Empleados se cruzaron "
        "con Accesos.fecha_hora, resultado y Taquilla.fecha, id_empleado. Una acción posterior a la baja cuenta desde el día siguiente porque la ficha no indica la hora.",
        "La búsqueda de fallos agrupa Accesos.accion, resultado, fecha_hora, usuario e ip. Cinco intentos en quince minutos es el criterio de revisión de esta práctica. "
        "Las IP habituales del archivo pertenecen a 10.0.0.0/8. Se usa ese patrón porque LEEME no proporciona un inventario oficial de redes autorizadas.",
        "Para ventas se compararon Taquilla.canal, hora, descuento_pct e id_empleado con Cines.hora_apertura, hora_cierre y Empleados.nivel_acceso. "
        "El importe previo al descuento surge de Taquilla.boletos × precio_unitario. Los importes cobrados proceden de Taquilla.total.",
        "La tasa de anulaciones divide el conteo de Taquilla.estado = Anulada entre todas las operaciones del mismo grupo. "
        "Se contrastó con la referencia aproximada de 1 % de LEEME. La concentración justifica revisar comprobantes antes de atribuir fraude.",
        "Los IDs de pago proceden de Taquilla.id_venta, metodo_pago y referencia_pago. Las comprobaciones sobre claves y cuentas compartidas se hicieron en Empleados.notas. "
        "Los IDs de eventos proceden de Accesos.id_registro. Los rangos incluyen ambos extremos."
    ]
    nota = max(1, 10-len(por_politica))
    bloques = ["# CineIstmo | Revisión de seguridad", "Octubre y noviembre de 2026. Revisión de los registros ficticios y de las siete políticas de la hoja LEEME.",
               "## Hallazgos", tab, "## Exportación de datos y permisos",
               f"Hubo {len(exportaciones)} exportaciones exitosas y {len(export_no_admin)} correspondieron a cuentas sin nivel admin. "
               "El nivel de acceso permite comprobar el permiso. La identidad de quien realmente usó la cuenta requiere otra evidencia."]
    if exp_fuera and repetidos:
        for r in exp_fuera:
            relacionados = [x for x in externos if x["usuario"] == r["usuario"] and x["ip"] == r["ip"] and x["fecha_hora"].date()==r["fecha_hora"].date()
                            and x["fecha_hora"] <= r["fecha_hora"]]
            inicios = [x for x in relacionados if x["accion"]=="inicio_sesion" and x["resultado"]=="Exitoso"]
            fallos = [x for x in relacionados if x["resultado"]=="Fallido"]
            if inicios and fallos:
                bloques.append(f"El {r['fecha_hora']:%d/%m/%Y} la cuenta {cuentas[r['usuario']]['id_empleado']} registró "
                               f"{len(fallos)} fallos desde el mismo origen. El acceso exitoso de las {inicios[-1]['fecha_hora']:%H:%M:%S} "
                               f"({inicios[-1]['id_registro']}) precedió a la exportación de las {r['fecha_hora']:%H:%M:%S} ({r['id_registro']}). "
                               "Accesos.detalle identifica las hojas Empleados y Taquilla. La secuencia es compatible con un uso indebido.")
    bloques += ["## Cómo se comprobó", *controles, "## Tres acciones urgentes",
                "1. **Contener la sesión administrativa sospechosa.** Cerrar las sesiones de la cuenta implicada, rotar su clave, habilitar un segundo factor y conservar el registro de la exportación para determinar su alcance.",
                "2. **Corregir los permisos y las bajas.** Desactivar la cuenta que siguió operando tras su baja, revisar sus ventas y exigir nivel admin en cada cambio de precio o exportación.",
                "3. **Retirar los datos sensibles expuestos.** Restringir el acceso a los registros afectados, sustituir las referencias completas y eliminar las claves en texto visible en el sistema de la empresa. Conservar la fuente original de la práctica.",
                "## Nota de seguridad",
                f"**{nota}/10**, donde 10 representa mayor cumplimiento. Se parte de 10 y se descuenta un punto por cada política de LEEME con evidencia de incumplimiento o desviación. "
                f"Se descontaron {len(por_politica)} puntos por las políticas {', '.join(map(str,sorted(por_politica)))}. "
                "La política 7 se valora por el exceso y la concentración de anulaciones. Varias señales de la misma política descuentan una sola vez. Es una escala académica."]
    guardar("seguridad.md", bloques)


if __name__ == "__main__":
    seguridad()
