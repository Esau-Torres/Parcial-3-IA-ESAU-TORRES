/* Generado por scripts/panel_datos.py. No editar a mano. */
window.DATOS_PANEL = {
  "meta": {
    "titulo": "Panel de CineIstmo",
    "periodo": {
      "inicio": "01/10/2026",
      "fin": "30/11/2026"
    },
    "moneda": "USD",
    "generado": "2026-12-10T19:56:35",
    "fuentes": [
      "Taquilla.pais, total, estado, id_venta, id_pelicula, boletos",
      "Dulceria.pais, total, id_venta_relacionada",
      "Peliculas.id_pelicula, titulo",
      "Cines.id_cine, hora_apertura, hora_cierre",
      "Empleados.id_empleado, usuario, nivel_acceso, estado, fecha_baja, notas",
      "Accesos.fecha_hora, usuario, ip, accion, resultado"
    ],
    "privacidad": "Sin nombres completos, usuarios, números de tarjeta, referencias de pago ni contraseñas.",
    "detalle_seguridad": "reportes/seguridad.md"
  },
  "resumen": {
    "taquilla": {
      "valor": 48417.65,
      "texto": "$48,417.65"
    },
    "dulceria": {
      "valor": 23982.09,
      "texto": "$23,982.09"
    },
    "total": {
      "valor": 72399.74,
      "texto": "$72,399.74"
    },
    "porcentaje_taquilla": "66.9%",
    "ventas_completadas": 3194,
    "ventas_totales": 3261,
    "anuladas": {
      "cantidad": 67,
      "monto": {
        "valor": 921.2,
        "texto": "$921.20"
      }
    }
  },
  "paises": [
    {
      "pais": "Costa Rica",
      "taquilla": {
        "valor": 11003.45,
        "texto": "$11,003.45"
      },
      "dulceria": {
        "valor": 5761.29,
        "texto": "$5,761.29"
      },
      "total": {
        "valor": 16764.74,
        "texto": "$16,764.74"
      }
    },
    {
      "pais": "El Salvador",
      "taquilla": {
        "valor": 10876.7,
        "texto": "$10,876.70"
      },
      "dulceria": {
        "valor": 5822.32,
        "texto": "$5,822.32"
      },
      "total": {
        "valor": 16699.02,
        "texto": "$16,699.02"
      }
    },
    {
      "pais": "Panamá",
      "taquilla": {
        "valor": 9329.45,
        "texto": "$9,329.45"
      },
      "dulceria": {
        "valor": 4464.0,
        "texto": "$4,464.00"
      },
      "total": {
        "valor": 13793.45,
        "texto": "$13,793.45"
      }
    },
    {
      "pais": "Guatemala",
      "taquilla": {
        "valor": 8507.85,
        "texto": "$8,507.85"
      },
      "dulceria": {
        "valor": 3511.75,
        "texto": "$3,511.75"
      },
      "total": {
        "valor": 12019.6,
        "texto": "$12,019.60"
      }
    },
    {
      "pais": "Honduras",
      "taquilla": {
        "valor": 7496.95,
        "texto": "$7,496.95"
      },
      "dulceria": {
        "valor": 3734.84,
        "texto": "$3,734.84"
      },
      "total": {
        "valor": 11231.79,
        "texto": "$11,231.79"
      }
    },
    {
      "pais": "Nicaragua",
      "taquilla": {
        "valor": 1203.25,
        "texto": "$1,203.25"
      },
      "dulceria": {
        "valor": 687.89,
        "texto": "$687.89"
      },
      "total": {
        "valor": 1891.14,
        "texto": "$1,891.14"
      }
    }
  ],
  "peliculas": [
    {
      "puesto": 1,
      "titulo": "Guardianes del Volcán",
      "ingreso": {
        "valor": 13971.35,
        "texto": "$13,971.35"
      },
      "porcentaje_texto": "28.86%",
      "porcentaje_valor": 28.855902754470737
    },
    {
      "puesto": 2,
      "titulo": "La Última Pupusa",
      "ingreso": {
        "valor": 7280.8,
        "texto": "$7,280.80"
      },
      "porcentaje_texto": "15.04%",
      "porcentaje_valor": 15.037491493288089
    },
    {
      "puesto": 3,
      "titulo": "Robots de la Selva",
      "ingreso": {
        "valor": 5553.55,
        "texto": "$5,553.55"
      },
      "porcentaje_texto": "11.47%",
      "porcentaje_valor": 11.470094066936333
    },
    {
      "puesto": 4,
      "titulo": "Misión Cayo Perdido",
      "ingreso": {
        "valor": 4612.6,
        "texto": "$4,612.60"
      },
      "porcentaje_texto": "9.53%",
      "porcentaje_valor": 9.526691196288956
    },
    {
      "puesto": 5,
      "titulo": "El Grito del Cadejo",
      "ingreso": {
        "valor": 4210.25,
        "texto": "$4,210.25"
      },
      "porcentaje_texto": "8.70%",
      "porcentaje_valor": 8.695692583179895
    }
  ],
  "alertas": {
    "total_hallazgos": 10,
    "por_gravedad": {
      "Alta": 8,
      "Media": 2,
      "Baja": 0
    },
    "por_categoria": [
      {
        "categoria": "Operación de ventas",
        "hallazgos": 3,
        "gravedad_maxima": "Alta",
        "unidad_hallazgos": "hallazgos"
      },
      {
        "categoria": "Accesos e inicios de sesión",
        "hallazgos": 2,
        "gravedad_maxima": "Alta",
        "unidad_hallazgos": "hallazgos"
      },
      {
        "categoria": "Personal y cuentas",
        "hallazgos": 2,
        "gravedad_maxima": "Alta",
        "unidad_hallazgos": "hallazgos"
      },
      {
        "categoria": "Protección de datos",
        "hallazgos": 2,
        "gravedad_maxima": "Alta",
        "unidad_hallazgos": "hallazgos"
      },
      {
        "categoria": "Permisos administrativos",
        "hallazgos": 1,
        "gravedad_maxima": "Alta",
        "unidad_hallazgos": "hallazgo"
      }
    ],
    "detalle": [
      {
        "tipo": "Intentos fallidos repetidos",
        "categoria": "Accesos e inicios de sesión",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 37,
        "casos_texto": "37 intentos",
        "unidad": "intentos",
        "resumen": "37 intentos fallidos en una secuencia repetida."
      },
      {
        "tipo": "Accesos desde una dirección externa",
        "categoria": "Accesos e inicios de sesión",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 39,
        "casos_texto": "39 eventos",
        "unidad": "eventos",
        "resumen": "39 eventos desde una dirección fuera del rango interno, con 2 operaciones exitosas y 1 exportación exitosa."
      },
      {
        "tipo": "Cuenta de personal dada de baja con actividad",
        "categoria": "Personal y cuentas",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 1,
        "casos_texto": "1 cuenta",
        "unidad": "cuentas",
        "resumen": "1 cuenta con baja siguió con 9 accesos exitosos y 9 ventas después de la fecha de baja."
      },
      {
        "tipo": "Ventas de ventanilla fuera de horario",
        "categoria": "Operación de ventas",
        "gravedad": "Media",
        "hallazgos": 1,
        "casos": 7,
        "casos_texto": "7 ventas",
        "unidad": "ventas",
        "resumen": "7 ventas en ventanilla fuera del horario de la sede."
      },
      {
        "tipo": "Descuentos por encima de la regla",
        "categoria": "Operación de ventas",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 12,
        "casos_texto": "12 ventas",
        "unidad": "ventas",
        "resumen": "12 ventas con descuentos fuera de la regla aplicable; el mayor fue de 100 % y 12 superan el máximo absoluto de 50 %."
      },
      {
        "tipo": "Anulaciones concentradas",
        "categoria": "Operación de ventas",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 67,
        "casos_texto": "67 ventas",
        "unidad": "ventas",
        "resumen": "67 anuladas de 3,261 operaciones (2.05%). La sede CI-HN01 concentra 39 de 325 (12.00%) y una cuenta concentra 38 de 94 (40.43%)."
      },
      {
        "tipo": "Cambios de precio sin nivel admin",
        "categoria": "Permisos administrativos",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 3,
        "casos_texto": "3 cambios",
        "unidad": "cambios",
        "resumen": "3 cambios de precio realizados por cuentas sin nivel admin. Hubo 19 exportaciones exitosas y 0 correspondieron a cuentas sin nivel admin."
      },
      {
        "tipo": "Tarjetas completas expuestas",
        "categoria": "Protección de datos",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 15,
        "casos_texto": "15 pagos",
        "unidad": "pagos",
        "resumen": "15 pagos incluyen un número de tarjeta de prueba completo. El panel no muestra los números."
      },
      {
        "tipo": "Clave visible en notas de personal",
        "categoria": "Protección de datos",
        "gravedad": "Alta",
        "hallazgos": 1,
        "casos": 1,
        "casos_texto": "1 ficha",
        "unidad": "fichas",
        "resumen": "Clave visible en 1 ficha de personal. El panel no muestra la clave."
      },
      {
        "tipo": "Cuenta compartida",
        "categoria": "Personal y cuentas",
        "gravedad": "Media",
        "hallazgos": 1,
        "casos": 1,
        "casos_texto": "1 cuenta",
        "unidad": "cuentas",
        "resumen": "1 caso documentado de una cuenta compartida entre turnos."
      }
    ]
  }
};
