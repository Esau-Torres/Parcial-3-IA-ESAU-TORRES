(function () {
  "use strict";

  var datos = window.DATOS_PANEL;

  function crear(etiqueta, clase, texto) {
    var nodo = document.createElement(etiqueta);
    if (clase) {
      nodo.className = clase;
    }
    if (texto !== undefined) {
      nodo.textContent = texto;
    }
    return nodo;
  }

  function numero(valor) {
    return Number(valor).toLocaleString("en-US");
  }

  function mostrarError(mensaje) {
    var aviso = crear("p", "aviso", mensaje);
    document.getElementById("contenido").prepend(aviso);
  }

  if (!datos || !datos.meta || !datos.resumen || !datos.alertas) {
    mostrarError("No se encontró el archivo de datos del panel. Ejecuta py scripts/panel_datos.py y vuelve a abrir esta página.");
    return;
  }

  function renderPeriodo() {
    var periodo = datos.meta.periodo;
    document.getElementById("periodo").textContent =
      "Del " + periodo.inicio + " al " + periodo.fin + " · Montos en USD";
  }

  function tarjeta(etiqueta, valor, detalle, tono) {
    var articulo = crear("article", "tarjeta tarjeta--" + tono);
    articulo.append(
      crear("p", "tarjeta__etiqueta", etiqueta),
      crear("p", "tarjeta__valor", valor),
      crear("p", "tarjeta__detalle", detalle)
    );
    return articulo;
  }

  function renderResumen() {
    var contenedor = document.getElementById("tarjetas-resumen");
    contenedor.replaceChildren(
      tarjeta(
        "Ingresos de taquilla",
        datos.resumen.taquilla.texto,
        numero(datos.resumen.ventas_completadas) + " ventas completadas",
        "taquilla"
      ),
      tarjeta(
        "Ingresos de dulcería",
        datos.resumen.dulceria.texto,
        "Productos vinculados a ventas completadas",
        "dulceria"
      ),
      tarjeta(
        "Ingreso conjunto",
        datos.resumen.total.texto,
        datos.resumen.porcentaje_taquilla + " proviene de taquilla",
        "total"
      )
    );
    document.getElementById("nota-anuladas").textContent =
      "Se excluyeron " + numero(datos.resumen.anuladas.cantidad) +
      " operaciones anuladas por " + datos.resumen.anuladas.monto.texto + ".";
  }

  var seleccionPais = "todos";

  function crearOpcionesPais() {
    var select = document.getElementById("filtro-pais");
    var opciones = [new Option("Todos los países", "todos")];
    datos.paises.forEach(function (pais) {
      opciones.push(new Option(pais.pais, pais.pais));
    });
    select.replaceChildren.apply(select, opciones);
    select.addEventListener("change", function () {
      seleccionPais = select.value;
      renderPaises();
    });
  }

  function crearFilaGrafico(pais, maximo) {
    var fila = crear("div", "grafico__fila");
    fila.dataset.pais = pais.pais;
    var carril = crear("div", "grafico__carril");
    var barra = crear("div", "grafico__barra");
    barra.style.width = Math.max(2, (pais.total.valor / maximo) * 100).toFixed(2) + "%";
    carril.append(barra);
    fila.append(
      crear("span", "grafico__etiqueta", pais.pais),
      carril,
      crear("span", "grafico__valor", pais.total.texto)
    );
    return fila;
  }

  function crearFilaPais(pais) {
    var fila = document.createElement("tr");
    var celdaPais = crear("th", "fila__pais", pais.pais);
    celdaPais.scope = "row";
    fila.append(
      celdaPais,
      crear("td", "num", pais.taquilla.texto),
      crear("td", "num", pais.dulceria.texto),
      crear("td", "num num--fuerte", pais.total.texto)
    );
    return fila;
  }

  function renderDetallePais(pais) {
    var detalle = document.getElementById("detalle-pais");
    if (!pais) {
      detalle.hidden = true;
      detalle.replaceChildren();
      return;
    }
    var bloques = [
      ["Taquilla", pais.taquilla.texto],
      ["Dulcería", pais.dulceria.texto],
      ["Total del país", pais.total.texto]
    ];
    detalle.replaceChildren.apply(detalle, bloques.map(function (bloque) {
      var caja = crear("div", "detalle-pais");
      caja.append(
        crear("p", "detalle-pais__etiqueta", bloque[0]),
        crear("p", "detalle-pais__valor", bloque[1])
      );
      return caja;
    }));
    detalle.hidden = false;
  }

  function renderPaises() {
    var maximo = Math.max.apply(null, datos.paises.map(function (pais) {
      return pais.total.valor;
    }));
    var grafico = document.getElementById("grafico-paises");
    var filas = datos.paises.filter(function (pais) {
      return seleccionPais === "todos" || pais.pais === seleccionPais;
    });

    grafico.replaceChildren.apply(grafico, datos.paises.map(function (pais) {
      var fila = crearFilaGrafico(pais, maximo);
      if (seleccionPais !== "todos") {
        fila.classList.toggle("grafico__fila--activa", pais.pais === seleccionPais);
        fila.classList.toggle("grafico__fila--atenuada", pais.pais !== seleccionPais);
      }
      return fila;
    }));

    document.getElementById("tabla-paises-cuerpo").replaceChildren.apply(
      document.getElementById("tabla-paises-cuerpo"),
      filas.map(crearFilaPais)
    );
    document.getElementById("total-pais-taquilla").textContent = datos.resumen.taquilla.texto;
    document.getElementById("total-pais-dulceria").textContent = datos.resumen.dulceria.texto;
    document.getElementById("total-pais-total").textContent = datos.resumen.total.texto;

    var pais = datos.paises.find(function (item) {
      return item.pais === seleccionPais;
    });
    renderDetallePais(pais || null);
    document.getElementById("estado-filtro").textContent = pais
      ? "Filtro activo: la tabla muestra solo " + pais.pais + ". El gráfico resalta su barra."
      : "Se muestran los " + datos.paises.length + " países.";
  }

  function renderPeliculas() {
    var cuerpo = document.getElementById("tabla-peliculas-cuerpo");
    cuerpo.replaceChildren.apply(cuerpo, datos.peliculas.map(function (pelicula) {
      var fila = document.createElement("tr");
      var puesto = document.createElement("td");
      puesto.append(crear("span", "puesto", String(pelicula.puesto)));
      var titulo = crear("th", "fila__pais", pelicula.titulo);
      titulo.scope = "row";
      var participacion = document.createElement("td");
      var caja = crear("div", "participacion");
      var carril = crear("div", "participacion__carril");
      var barra = crear("div", "participacion__barra");
      barra.style.width = Math.min(100, Math.max(1, pelicula.porcentaje_valor)).toFixed(2) + "%";
      carril.append(barra);
      caja.append(carril, crear("span", "participacion__texto", pelicula.porcentaje_texto));
      participacion.append(caja);
      fila.append(
        puesto,
        titulo,
        crear("td", "num num--fuerte", pelicula.ingreso.texto),
        participacion
      );
      return fila;
    }));
  }

  function crearChip(etiqueta, valor, tono) {
    var chip = crear("div", "chip chip--" + tono);
    chip.append(
      crear("strong", null, numero(valor)),
      crear("span", null, etiqueta)
    );
    return chip;
  }

  function crearBadge(gravedad) {
    return crear("span", "badge badge--" + gravedad.toLowerCase(), gravedad);
  }

  function renderAlertas() {
    var resumen = document.getElementById("alertas-resumen");
    resumen.replaceChildren(
      crearChip("hallazgos en total", datos.alertas.total_hallazgos, "total"),
      crearChip("de gravedad alta", datos.alertas.por_gravedad.Alta, "alta"),
      crearChip("de gravedad media", datos.alertas.por_gravedad.Media, "media"),
      crearChip("de gravedad baja", datos.alertas.por_gravedad.Baja, "baja")
    );

    var categorias = document.getElementById("alertas-categorias");
    categorias.replaceChildren.apply(categorias, datos.alertas.por_categoria.map(function (categoria) {
      var tarjetaCategoria = crear("article", "categoria-card");
      var dato = crear("p", "categoria-card__dato");
      dato.append(
        crear("strong", null, String(categoria.hallazgos)),
        crear("span", null, categoria.unidad_hallazgos)
      );
      tarjetaCategoria.append(
        crear("p", "categoria-card__nombre", categoria.categoria),
        dato,
        crearBadge(categoria.gravedad_maxima)
      );
      return tarjetaCategoria;
    }));

    var detalle = document.getElementById("tabla-alertas-cuerpo");
    detalle.replaceChildren.apply(detalle, datos.alertas.detalle.map(function (alerta) {
      var fila = document.createElement("tr");
      var tipo = document.createElement("th");
      tipo.className = "celda-tipo";
      tipo.scope = "row";
      tipo.append(
        crear("span", "celda-tipo__titulo", alerta.tipo),
        crear("span", "celda-tipo__resumen", alerta.resumen)
      );
      var gravedad = document.createElement("td");
      gravedad.append(crearBadge(alerta.gravedad));
      fila.append(
        tipo,
        crear("td", "celda-categoria", alerta.categoria),
        gravedad,
        crear("td", "num", String(alerta.hallazgos)),
        crear("td", "num", alerta.casos_texto)
      );
      return fila;
    }));
  }

  function renderFuentes() {
    var lista = document.getElementById("fuentes-lista");
    lista.replaceChildren.apply(lista, datos.meta.fuentes.map(function (fuente) {
      var elemento = document.createElement("li");
      elemento.append(crear("code", null, fuente));
      return elemento;
    }));
    document.getElementById("generado").textContent = String(datos.meta.generado).replace("T", " ");
  }

  renderPeriodo();
  renderResumen();
  crearOpcionesPais();
  renderPaises();
  renderPeliculas();
  renderAlertas();
  renderFuentes();
})();
