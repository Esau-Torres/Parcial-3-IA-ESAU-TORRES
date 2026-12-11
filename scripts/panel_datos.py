"""Genera los datos estáticos del Panel de CineIstmo desde el libro local.

El panel consume ``panel/datos.js``. Este script no modifica el Excel ni los
reportes: solo lee el libro y escribe el archivo de datos del panel.
"""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from ipaddress import ip_address
import json
import re

from comun import RAIZ, fecha, hora, importe, leer, usd
from seguridad import RED_OBSERVADA, fallos_repetidos

CERO = Decimal("0")


def dinero(valor):
    """Devuelve el monto listo para mostrar y el valor numérico para graficar."""
    return {"valor": float(valor), "texto": usd(valor)}


def porcentaje(parte, total):
    return format(parte / total, ".2%")


def generar():
    libro = leer("Taquilla", "Dulceria", "Cines", "Peliculas", "Empleados", "Accesos")
    ventas = libro["Taquilla"]
    dulceria = libro["Dulceria"]
    log = libro["Accesos"]
    personal = libro["Empleados"]
    cines = {r["id_cine"]: r for r in libro["Cines"]}
    peliculas = {r["id_pelicula"]: r["titulo"] for r in libro["Peliculas"]}
    empleados = {r["id_empleado"]: r for r in personal}
    cuentas = {r["usuario"]: r for r in personal}

    completas = [r for r in ventas if r["estado"] == "Completada"]
    anuladas = [r for r in ventas if r["estado"] == "Anulada"]
    if len(completas) + len(anuladas) != len(ventas):
        raise ValueError("Hay un estado nuevo en Taquilla. Revisa su tratamiento.")

    ventas_por_id = {r["id_venta"]: r for r in ventas}
    paises = defaultdict(lambda: [CERO, CERO])
    recaudado = Counter()
    for r in completas:
        monto = importe(r["total"])
        paises[r["pais"]][0] += monto
        recaudado[r["id_pelicula"]] += monto
    for r in dulceria:
        if ventas_por_id[r["id_venta_relacionada"]]["estado"] != "Completada":
            continue
        paises[r["pais"]][1] += importe(r["total"])

    total_t = sum((t for t, _ in paises.values()), CERO)
    total_d = sum((d for _, d in paises.values()), CERO)
    total = total_t + total_d
    por_pais = sorted(
        ({"pais": pais, "taquilla": dinero(t), "dulceria": dinero(d), "total": dinero(t + d)}
         for pais, (t, d) in paises.items()),
        key=lambda fila: -fila["total"]["valor"],
    )
    ranking = sorted(recaudado, key=lambda p: (-recaudado[p], peliculas[p]))[:5]
    top_peliculas = [
        {
            "puesto": i,
            "titulo": peliculas[p],
            "ingreso": dinero(recaudado[p]),
            "porcentaje_texto": porcentaje(recaudado[p], total_t),
            "porcentaje_valor": float(recaudado[p] / total_t * 100),
        }
        for i, p in enumerate(ranking, 1)
    ]

    repetidos = fallos_repetidos(log)
    externos = [r for r in log if ip_address(r["ip"]) not in RED_OBSERVADA]
    exitos_fuera = [r for r in externos if r["resultado"] == "Exitoso"]
    exp_fuera = [r for r in exitos_fuera if r["accion"] == "exportar_datos"]

    bajas = []
    for e in personal:
        if e["estado"] != "Inactivo" or not e["fecha_baja"]:
            continue
        baja = fecha(e["fecha_baja"])
        posteriores = [r for r in log if r["usuario"] == e["usuario"]
                       and r["resultado"] == "Exitoso" and fecha(r["fecha_hora"]) > baja]
        trans = [r for r in ventas if r["id_empleado"] == e["id_empleado"]
                 and fecha(r["fecha"]) > baja]
        if posteriores or trans:
            bajas.append((e, posteriores, trans))
    accesos_baja = sum(len(p) for _, p, _ in bajas)
    ventas_baja = sum(len(t) for _, _, t in bajas)

    fuera_hora = []
    descuentos = []
    for r in ventas:
        c = cines[r["id_cine"]]
        fisica = r["canal"] == "Taquilla"
        if fisica and not hora(c["hora_apertura"]) <= hora(r["hora"]) <= hora(c["hora_cierre"]):
            fuera_hora.append(r)
        nivel = empleados.get(r["id_empleado"], {}).get("nivel_acceso")
        if r["descuento_pct"] > 50 or (fisica and nivel == "basico" and r["descuento_pct"] > 20):
            descuentos.append(r)
    mayores_50 = sum(r["descuento_pct"] > 50 for r in descuentos)
    mayor_descuento = max((r["descuento_pct"] for r in descuentos), default=0)

    por_cajero = defaultdict(list)
    for r in ventas:
        if r["id_empleado"]:
            por_cajero[r["id_empleado"]].append(r)
    clave, grupo = max(por_cajero.items(), key=lambda item: sum(r["estado"] == "Anulada" for r in item[1]))
    sede = empleados[clave]["id_cine"]
    grupo_sede = [r for r in ventas if r["id_cine"] == sede]
    anuladas_sede = sum(r["estado"] == "Anulada" for r in grupo_sede)
    anuladas_cuenta = sum(r["estado"] == "Anulada" for r in grupo)
    tasa_anuladas = len(anuladas) / len(ventas)
    tasa_sede = anuladas_sede / len(grupo_sede)
    tasa_cuenta = anuladas_cuenta / len(grupo)

    privilegiados = [r for r in log if r["accion"] in {"cambiar_precio", "exportar_datos"}
                     and r["resultado"] == "Exitoso"]
    sin_permiso = [r for r in privilegiados if cuentas[r["usuario"]]["nivel_acceso"] != "admin"]
    cambios_sin_admin = [r for r in sin_permiso if r["accion"] == "cambiar_precio"]
    exportaciones = [r for r in privilegiados if r["accion"] == "exportar_datos"]
    exportaciones_sin_admin = [r for r in sin_permiso if r["accion"] == "exportar_datos"]

    tarjetas = [r for r in ventas if r["metodo_pago"] == "Tarjeta" and
                re.fullmatch(r"(?:[0-9][ -]?){12,18}[0-9]", str(r["referencia_pago"]).strip())]
    claves = [r for r in personal if re.search(r"(?i)(clave|contraseña|password).*?[:=]\s*\S+", r["notas"] or "")]
    compartidas = [r for r in personal if re.search(r"(?i)compar(te|tid[oa]).*usuario|usuario.*compartid", r["notas"] or "")]

    detalle = []
    SINGULAR = {
        "intentos": "intento",
        "eventos": "evento",
        "cuentas": "cuenta",
        "ventas": "venta",
        "cambios": "cambio",
        "pagos": "pago",
        "fichas": "ficha",
    }

    def alerta(tipo, categoria, gravedad, casos, unidad, resumen):
        detalle.append({
            "tipo": tipo,
            "categoria": categoria,
            "gravedad": gravedad,
            "hallazgos": 1,
            "casos": casos,
            "casos_texto": f"{casos:,} " + (unidad if casos != 1 else SINGULAR[unidad]),
            "unidad": unidad,
            "resumen": resumen,
        })

    if repetidos:
        alerta("Intentos fallidos repetidos", "Accesos e inicios de sesión", "Alta",
               len(repetidos), "intentos",
               f"{len(repetidos)} intentos fallidos en una secuencia repetida.")
    if externos:
        alerta("Accesos desde una dirección externa", "Accesos e inicios de sesión", "Alta",
               len(externos), "eventos",
               f"{len(externos)} eventos desde una dirección fuera del rango interno, "
               f"con {len(exitos_fuera)} operaciones exitosas y {len(exp_fuera)} exportación exitosa.")
    if bajas:
        alerta("Cuenta de personal dada de baja con actividad", "Personal y cuentas", "Alta",
               len(bajas), "cuentas",
               f"{len(bajas)} cuenta con baja siguió con {accesos_baja} accesos exitosos "
               f"y {ventas_baja} ventas después de la fecha de baja.")
    if fuera_hora:
        alerta("Ventas de ventanilla fuera de horario", "Operación de ventas", "Media",
               len(fuera_hora), "ventas",
               f"{len(fuera_hora)} ventas en ventanilla fuera del horario de la sede.")
    if descuentos:
        alerta("Descuentos por encima de la regla", "Operación de ventas", "Alta",
               len(descuentos), "ventas",
               f"{len(descuentos)} ventas con descuentos fuera de la regla aplicable; "
               f"el mayor fue de {mayor_descuento} % y {mayores_50} superan el máximo absoluto de 50 %.")
    if tasa_anuladas > .01:
        alerta("Anulaciones concentradas", "Operación de ventas", "Alta",
               len(anuladas), "ventas",
               f"{len(anuladas)} anuladas de {len(ventas):,} operaciones ({tasa_anuladas:.2%}). "
               f"La sede {sede} concentra {anuladas_sede} de {len(grupo_sede)} ({tasa_sede:.2%}) "
               f"y una cuenta concentra {anuladas_cuenta} de {len(grupo)} ({tasa_cuenta:.2%}).")
    if cambios_sin_admin:
        alerta("Cambios de precio sin nivel admin", "Permisos administrativos", "Alta",
               len(cambios_sin_admin), "cambios",
               f"{len(cambios_sin_admin)} cambios de precio realizados por cuentas sin nivel admin. "
               f"Hubo {len(exportaciones)} exportaciones exitosas y {len(exportaciones_sin_admin)} "
               "correspondieron a cuentas sin nivel admin.")
    if tarjetas:
        alerta("Tarjetas completas expuestas", "Protección de datos", "Alta",
               len(tarjetas), "pagos",
               f"{len(tarjetas)} pagos incluyen un número de tarjeta de prueba completo. "
               "El panel no muestra los números.")
    if claves:
        alerta("Clave visible en notas de personal", "Protección de datos", "Alta",
               len(claves), "fichas",
               f"Clave visible en {len(claves)} ficha de personal. El panel no muestra la clave.")
    if compartidas:
        alerta("Cuenta compartida", "Personal y cuentas", "Media",
               len(compartidas), "cuentas",
               f"{len(compartidas)} caso documentado de una cuenta compartida entre turnos.")

    prioridad = {"Alta": 3, "Media": 2, "Baja": 1}
    categorias = {}
    for a in detalle:
        c = categorias.setdefault(a["categoria"], {"categoria": a["categoria"], "hallazgos": 0,
                                                   "gravedad_maxima": "Baja"})
        c["hallazgos"] += 1
        if prioridad[a["gravedad"]] > prioridad[c["gravedad_maxima"]]:
            c["gravedad_maxima"] = a["gravedad"]
    for c in categorias.values():
        c["unidad_hallazgos"] = "hallazgo" if c["hallazgos"] == 1 else "hallazgos"
    por_gravedad = {g: sum(a["gravedad"] == g for a in detalle) for g in ("Alta", "Media", "Baja")}

    inicio = min(fecha(r["fecha"]) for r in ventas)
    fin = max(fecha(r["fecha"]) for r in ventas)
    datos = {
        "meta": {
            "titulo": "Panel de CineIstmo",
            "periodo": {"inicio": f"{inicio:%d/%m/%Y}", "fin": f"{fin:%d/%m/%Y}"},
            "moneda": "USD",
            "generado": datetime.now().isoformat(timespec="seconds"),
            "fuentes": [
                "Taquilla.pais, total, estado, id_venta, id_pelicula, boletos",
                "Dulceria.pais, total, id_venta_relacionada",
                "Peliculas.id_pelicula, titulo",
                "Cines.id_cine, hora_apertura, hora_cierre",
                "Empleados.id_empleado, usuario, nivel_acceso, estado, fecha_baja, notas",
                "Accesos.fecha_hora, usuario, ip, accion, resultado",
            ],
            "privacidad": "Sin nombres completos, usuarios, números de tarjeta, referencias de pago ni contraseñas.",
            "detalle_seguridad": "reportes/seguridad.md",
        },
        "resumen": {
            "taquilla": dinero(total_t),
            "dulceria": dinero(total_d),
            "total": dinero(total),
            "porcentaje_taquilla": format(total_t / total, ".1%"),
            "ventas_completadas": len(completas),
            "ventas_totales": len(ventas),
            "anuladas": {
                "cantidad": len(anuladas),
                "monto": dinero(sum((importe(r["total"]) for r in anuladas), CERO)),
            },
        },
        "paises": por_pais,
        "peliculas": top_peliculas,
        "alertas": {
            "total_hallazgos": len(detalle),
            "por_gravedad": por_gravedad,
            "por_categoria": sorted(categorias.values(),
                                    key=lambda c: (-c["hallazgos"], c["categoria"])),
            "detalle": detalle,
        },
    }

    comprobar(datos, total_t, total_d)
    destino = RAIZ / "panel" / "datos.js"
    destino.parent.mkdir(exist_ok=True)
    texto = ("/* Generado por scripts/panel_datos.py. No editar a mano. */\n"
             "window.DATOS_PANEL = " + json.dumps(datos, ensure_ascii=False, indent=2) + ";\n")
    destino.write_text(texto, encoding="utf-8", newline="\n")
    print("Datos del panel guardados en", destino.relative_to(RAIZ))
    print("Taquilla:", usd(total_t), "| Dulcería:", usd(total_d), "| Total:", usd(total))
    print("Países:", len(por_pais), "| Películas:", len(top_peliculas),
          "| Hallazgos de seguridad:", len(detalle))


def comprobar(datos, total_t, total_d):
    suma_paises_t = sum((Decimal(str(p["taquilla"]["valor"])) for p in datos["paises"]), CERO)
    suma_paises_d = sum((Decimal(str(p["dulceria"]["valor"])) for p in datos["paises"]), CERO)
    if suma_paises_t != total_t.quantize(Decimal("0.01")):
        raise ValueError(f"La suma de taquilla por país no coincide: {suma_paises_t} != {total_t}")
    if suma_paises_d != total_d.quantize(Decimal("0.01")):
        raise ValueError(f"La suma de dulcería por país no coincide: {suma_paises_d} != {total_d}")
    if len(datos["peliculas"]) != 5:
        raise ValueError("El ranking debe tener cinco películas.")


if __name__ == "__main__":
    generar()
