"""Lectura local del libro y escritura atómica de los informes del parcial."""
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile
from openpyxl import load_workbook

RAIZ = Path(__file__).resolve().parents[1]
LIBRO = RAIZ / "datos" / "CineIstmo_reconstruido.xlsx"


def leer(*hojas):
    libro = load_workbook(LIBRO, read_only=True, data_only=True)
    try:
        datos = {}
        for nombre in hojas:
            filas = libro[nombre].values
            columnas = list(next(filas))
            datos[nombre] = [dict(zip(columnas, fila)) for fila in filas if any(v is not None for v in fila)]
        return datos
    finally:
        libro.close()


def fecha(valor):
    if isinstance(valor, datetime):
        return valor.date()
    return valor if isinstance(valor, date) else date.fromisoformat(valor[:10])


def hora(valor):
    return valor if isinstance(valor, time) else time.fromisoformat(valor)


def importe(valor):
    return Decimal(str(valor))


def usd(valor):
    return ("-" if valor < 0 else "") + f"${abs(valor):,.2f}"


def tabla(columnas, filas):
    def linea(celdas):
        return "| " + " | ".join(str(c).replace("|", "&#124;") for c in celdas) + " |"
    return "\n".join([linea(columnas), linea(["---"] * len(columnas)), *(linea(f) for f in filas)])


def guardar(nombre, bloques):
    destino = RAIZ / "reportes" / nombre
    destino.parent.mkdir(exist_ok=True)
    texto = "\n\n".join(bloques).strip() + "\n"
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=destino.parent, delete=False) as archivo:
        temporal = Path(archivo.name)
        archivo.write(texto)
    try:
        temporal.replace(destino)
    finally:
        temporal.unlink(missing_ok=True)
    print("Reporte guardado en", destino.relative_to(RAIZ))
