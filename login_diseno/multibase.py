"""Segunda fuente de datos: MySQL (distribuidor externo).

Integra los nodos PostgreSQL con la base MySQL `distribuidor_ext`.
Si MySQL no responde, los reportes siguen funcionando en modo degradado.
"""
import re
import unicodedata

import pymysql

from db import Nodo, todos_los_nodos

CFG_MYSQL = {
    "host": "localhost",
    "port": 3307,
    "user": "lector_ext",
    "password": "ext01lec",
    "database": "distribuidor_ext",
    "connect_timeout": 3,
    "cursorclass": pymysql.cursors.DictCursor,
}

AVISO_DEGRADADO = "Fuente externa no disponible: modo degradado (solo PostgreSQL)."


class FuenteNoDisponible(Exception):
    pass


def normalizar(texto):
    """Transformación: 'PARACETAMOL 500MG' y 'Paracetamol 500 mg' -> 'paracetamol 500mg'."""
    t = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    t = re.sub(r"\s+", " ", t.strip().lower())
    return re.sub(r"(\d)\s+(mg|g|ml)\b", r"\1\2", t)


def precios_proveedor():
    """Lee MySQL. Si no responde, lanza FuenteNoDisponible."""
    try:
        conn = pymysql.connect(**CFG_MYSQL)
    except pymysql.err.MySQLError as e:
        raise FuenteNoDisponible("MySQL no responde: {}".format(e))
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT sustancia, proveedor, precio_compra, entrega_dias, disponible "
                        "FROM precios_proveedor")
            return {normalizar(f["sustancia"]): f for f in cur.fetchall()}
    except pymysql.err.MySQLError as e:
        raise FuenteNoDisponible("Error al leer MySQL: {}".format(e))
    finally:
        conn.close()


def _con_fuente_externa():
    """Devuelve (datos_mysql, aviso). Nunca rompe el reporte."""
    try:
        return precios_proveedor(), None
    except FuenteNoDisponible:
        return {}, AVISO_DEGRADADO


def _nodos(nombres=None):
    return [n for n in todos_los_nodos() if nombres is None or n.nombre in nombres]


def _catalogo():
    """El catálogo es global (igual en los 3 nodos): se lee del primero que responda."""
    for nodo in todos_los_nodos():
        try:
            return nodo.consultar(
                "SELECT nombre, nombre_comercial, precio_unitario FROM medicamentos ORDER BY nombre")
        except Exception:
            continue
    raise RuntimeError("Ningún nodo PostgreSQL responde.")


# ---------------- REPORTE 1: margen de ganancia por medicamento ----------------
def reporte_margen():
    ext, aviso = _con_fuente_externa()
    salida = []
    for f in _catalogo():
        e = ext.get(normalizar(f["nombre"]))
        costo = float(e["precio_compra"]) if e else None
        venta = float(f["precio_unitario"])
        salida.append({
            "medicamento": f["nombre"],
            "precio_venta": venta,
            "costo": costo,
            "margen_pct": round((venta - costo) / venta * 100, 1) if costo else None,
            "proveedor": e["proveedor"] if e else "—",
        })
    return salida, aviso


# ---------------- REPORTE 2: reabastecimiento sugerido (nodos + MySQL) ----------------
def reporte_reabastecimiento(nombres=None):
    ext, aviso = _con_fuente_externa()
    salida = []
    for nodo in _nodos(nombres):
        for f in nodo.consultar(
                "SELECT m.nombre, i.existencia, i.stock_minimo FROM inventarios i "
                "JOIN medicamentos m USING (id_medicamento) "
                "WHERE i.existencia <= i.stock_minimo ORDER BY i.existencia"):
            e = ext.get(normalizar(f["nombre"]))
            salida.append({
                "sucursal": nodo.nombre,
                "medicamento": f["nombre"],
                "existencia": f["existencia"],
                "minimo": f["stock_minimo"],
                "pedir": max(f["stock_minimo"] * 2 - f["existencia"], 0),
                "proveedor": e["proveedor"] if e else "—",
                "entrega_dias": e["entrega_dias"] if e else None,
                "disponible": bool(e["disponible"]) if e else None,
            })
    return salida, aviso


# ---------------- REPORTE 3: utilidad estimada por sucursal ----------------
def reporte_utilidad(nombres=None):
    ext, aviso = _con_fuente_externa()
    salida = []
    for nodo in _nodos(nombres):
        ventas = nodo.consultar(
            "SELECT m.nombre, SUM(d.cantidad) AS uds, SUM(d.subtotal) AS ingreso "
            "FROM detalle_venta d JOIN medicamentos m USING (id_medicamento) GROUP BY m.nombre")
        ingreso = sum(float(v["ingreso"]) for v in ventas)
        costo = sum(int(v["uds"]) * float(ext[normalizar(v["nombre"])]["precio_compra"])
                    for v in ventas if normalizar(v["nombre"]) in ext)
        salida.append({
            "sucursal": nodo.nombre,
            "ingreso": round(ingreso, 2),
            "costo": round(costo, 2) if ext else None,
            "utilidad": round(ingreso - costo, 2) if ext else None,
        })
    return salida, aviso
