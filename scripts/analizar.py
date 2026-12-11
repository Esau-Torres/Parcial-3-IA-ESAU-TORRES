"""Genera los seis apartados comerciales usando los importes registrados en Excel."""
from collections import Counter, defaultdict
from datetime import timedelta
from comun import fecha, guardar, importe, leer, tabla, usd

DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


def analizar():
    libro = leer("Taquilla", "Dulceria", "Cines", "Peliculas")
    ventas = libro["Taquilla"]
    cines = {r["id_cine"]: r for r in libro["Cines"]}
    peliculas = {r["id_pelicula"]: r["titulo"] for r in libro["Peliculas"]}
    completas = [r for r in ventas if r["estado"] == "Completada"]
    anuladas = [r for r in ventas if r["estado"] == "Anulada"]
    if len(completas) + len(anuladas) != len(ventas):
        raise ValueError("Hay un estado nuevo en Taquilla. Revisa su tratamiento.")
    ventas_por_id = {r["id_venta"]: r for r in ventas}
    paises, meses, semana = (defaultdict(lambda: [0, 0]) for _ in range(3))
    recaudado, boletos, boletos_dia = Counter(), Counter(), Counter()
    for columna, filas in enumerate((completas, libro["Dulceria"])):
        for r in filas:
            if columna == 1 and ventas_por_id[r["id_venta_relacionada"]]["estado"] != "Completada":
                continue
            dia = fecha(r["fecha"])
            dinero = importe(r["total"])
            for grupos, clave in ((paises, r["pais"]), (meses, dia.month), (semana, dia.weekday())):
                grupos[clave][columna] += dinero
            if columna == 0:
                recaudado[r["id_pelicula"]] += dinero
                boletos[r["id_cine"]] += r["boletos"]
                boletos_dia[dia.weekday()] += r["boletos"]

    total_t, total_d = map(sum, zip(*paises.values()))
    total = total_t + total_d
    por_pais = sorted(paises.items(), key=lambda item: -sum(item[1]))
    ranking = sorted(recaudado, key=lambda p: (-recaudado[p], peliculas[p]))[:5]
    orden_cines = sorted(cines, key=lambda c: boletos[c] / cines[c]["butacas"])
    cine = orden_cines[0]
    inicio, fin = min(fecha(r["fecha"]) for r in ventas), max(fecha(r["fecha"]) for r in ventas)
    dias_periodo = Counter((inicio + timedelta(days=i)).weekday() for i in range((fin - inicio).days+1))
    mayor = max(semana, key=lambda n: sum(semana[n]))
    menor = min(semana, key=lambda n: sum(semana[n]))
    mayor_media = max(semana, key=lambda n: sum(semana[n])/dias_periodo[n])
    menor_media = min(semana, key=lambda n: sum(semana[n])/dias_periodo[n])
    max_taq = max(semana, key=lambda n: semana[n][0])
    oct_, nov = meses[10], meses[11]
    variacion = sum(nov) - sum(oct_)
    excluido = sum(importe(r["total"]) for r in anuladas)
    def mensual(espec, anterior, actual):
        return [espec, usd(anterior), usd(actual), usd(actual-anterior),
                f"{(actual/anterior-1)*100:+.2f} %" if anterior else "Sin base"]
    guardar("analisis.md", [
        "# CineIstmo | Análisis comercial",
        f"Del {inicio:%d/%m/%Y} al {fin:%d/%m/%Y}, CineIstmo registró **{usd(total)}** entre boletos y dulcería. "
        f"Las ventas de boletos aportaron {total_t/total:.1%} del ingreso.",
        "## 1. Ingresos por país",
        tabla(["País", "Taquilla (USD)", "Dulcería (USD)", "Total (USD)"],
              [[p, usd(t), usd(d), usd(t+d)] for p,(t,d) in por_pais]
              + [["**Total**", usd(total_t), usd(total_d), "**"+usd(total)+"**"]]),
        f"Se contaron {len(completas):,} de {len(ventas):,} operaciones de boletos. Las {len(anuladas)} anuladas "
        f"sumaban {usd(excluido)} y quedaron fuera del ingreso. Se sumó cada artículo de dulcería una sola vez.",
        "Fuente: `Taquilla.pais, total, estado, id_venta` y `Dulceria.pais, total, id_ticket, id_venta_relacionada`. "
        "Se agrega cada hoja por separado. La venta asociada permite verificar el estado sin multiplicar el importe del boleto.",
        "## 2. Las cinco películas con mayor ingreso de taquilla",
        tabla(["Puesto", "Película", "Ingreso (USD)", "% de taquilla"],
              [[i, peliculas[p], usd(recaudado[p]), f"{recaudado[p]/total_t:.2%}"] for i,p in enumerate(ranking,1)]),
        "Fuente: suma de `Taquilla.total`, con `estado = Completada`, agrupada por `Taquilla.id_pelicula`. "
        "El título proviene de `Peliculas.id_pelicula, titulo`.",
        "## 3. Cine con menor ocupación",
        f"**{cines[cine]['nombre']}** ({cine}) vendió {boletos[cine]:,} boletos y dispone de {cines[cine]['butacas']:,} butacas. "
        f"El cociente del período es **{boletos[cine]/cines[cine]['butacas']:.4f} boletos por butaca** "
        f"({100*boletos[cine]/cines[cine]['butacas']:.2f} % según la fórmula de la consigna). "
        "Una misma butaca puede venderse en varias funciones. Para medir el porcentaje de asientos ocupados por función haría falta la programación de salas.",
        tabla(["Tres cines con el menor cociente", "Boletos", "Butacas", "Boletos por butaca"],
              [[cines[c]["nombre"], f"{boletos[c]:,}", f"{cines[c]['butacas']:,}", f"{boletos[c]/cines[c]['butacas']:.4f}"] for c in orden_cines[:3]]),
        "Fuente: suma de `Taquilla.boletos` completados por `Taquilla.id_cine`, dividida entre `Cines.butacas` de esa sede. Nombre en `Cines.nombre`.",
        "## 4. Días de mayor y menor venta",
        f"Por ingreso conjunto acumulado, **{DIAS[mayor]}** fue el día más fuerte ({usd(sum(semana[mayor]))}) "
        f"y **{DIAS[menor]}** fue el más bajo ({usd(sum(semana[menor]))}). Si se cuentan solo dólares de taquilla, lidera el {DIAS[max_taq]} "
        f"con {usd(semana[max_taq][0])}. Al dividir el ingreso conjunto entre las veces que aparece cada día, el {DIAS[mayor_media]} conserva el primer lugar y el {DIAS[menor_media]} tiene el promedio más bajo ({usd(sum(semana[menor_media])/dias_periodo[menor_media])}).",
        tabla(["Día", "Fechas", "Boletos", "Taquilla", "Dulcería", "Total", "Total por fecha"],
              [[n.capitalize(), dias_periodo[i], f"{boletos_dia[i]:,}", usd(semana[i][0]), usd(semana[i][1]),
                usd(sum(semana[i])), usd(sum(semana[i])/dias_periodo[i])] for i,n in enumerate(DIAS)]),
        "Fuente: día de la semana de `Taquilla.fecha` y `Dulceria.fecha`, ventas válidas y columnas de ingreso del apartado 1. "
        "Los boletos provienen de `Taquilla.boletos`. Las fechas son días calendario del período, incluidos los de ingreso cero.",
        "## 5. Comparación de octubre y noviembre de 2026",
        tabla(["Rubro", "Octubre", "Noviembre", "Diferencia", "Variación"],
              [mensual("Taquilla",oct_[0],nov[0]), mensual("Dulcería",oct_[1],nov[1]),
               mensual("Total",sum(oct_),sum(nov))]),
        f"El ingreso conjunto de noviembre {'bajó' if variacion<0 else 'subió'} {usd(abs(variacion))} frente a octubre. "
        "La variación usa octubre como base. Los totales mensuales incluyen todos los días de cada mes.",
        "Fuente: `Taquilla.fecha, total, estado` y `Dulceria.fecha, total, id_venta_relacionada`, con el mismo criterio del apartado 1.",
        "## 6. Tres recomendaciones para gerencia",
        f"1. **Ajustar personal y existencias al fin de semana.** El {DIAS[mayor]} generó {usd(sum(semana[mayor]))} "
        f"y el {DIAS[menor]} generó {usd(sum(semana[menor]))}. Usar el promedio por fecha del apartado 4 para planificar turnos y reposición.",
        f"2. **Probar un cambio de horario en {cines[cine]['nombre']}.** Su cociente fue el más bajo de las {len(cines)} sedes. "
        "Registrar funciones y butacas ofrecidas durante la prueba para medir si mejora la asistencia por función (apartado 3).",
        f"3. **Probar una combinación de boleto y dulcería en funciones de {peliculas[ranking[0]]}.** "
        f"La película aportó {recaudado[ranking[0]]/total_t:.2%} de la taquilla. Comparar el gasto de dulcería por boleto "
        "en funciones comparables antes de ampliar la promoción (apartados 1 y 2).",
    ])

if __name__ == "__main__":
    analizar()
