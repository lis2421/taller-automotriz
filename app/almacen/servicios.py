from decimal import Decimal
from app.compartido.conexion import obtener_conexion

TIPOS_MOVIMIENTO = ("entrada", "salida_orden", "venta_mostrador")


def registrar_repuesto(
    referencia: str,
    nombre: str,
    categoria: str,
    proveedor: str,
    precio_compra: float | Decimal,
    ganancia: float | Decimal,
    stock: int = 0,
    ubicacion: str | None = None,
) -> int:
    """Crea un repuesto nuevo calculando automáticamente su valor de venta."""
    valor_venta = Decimal(str(precio_compra)) + Decimal(str(ganancia))
    sql = """
        INSERT INTO repuestos (
            referencia, nombre, categoria, proveedor, ubicacion,
            stock, precio_compra, ganancia, valor_venta
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                sql,
                (
                    referencia.upper().strip(),
                    nombre,
                    categoria,
                    proveedor,
                    ubicacion,
                    stock,
                    precio_compra,
                    ganancia,
                    valor_venta,
                ),
            )
            repuesto_id = cursor.fetchone()[0]
        conexion.commit()
    return repuesto_id


def registrar_movimiento(
    repuesto_id: int,
    tipo_movimiento: str,
    cantidad: int,
    orden_id: int | None = None,
    tecnico_responsable: str | None = None,
) -> int:
    """Registra una entrada o salida y actualiza el stock en una misma transacción."""
    if tipo_movimiento not in TIPOS_MOVIMIENTO:
        raise ValueError(f"Tipo inválido. Usa uno de: {TIPOS_MOVIMIENTO}")
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor a 0.")

    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT stock FROM repuestos WHERE id = %s FOR UPDATE;", (repuesto_id,))
            fila = cursor.fetchone()
            if not fila:
                raise ValueError(f"No existe un repuesto con ID {repuesto_id}.")

            stock_actual = fila[0]
            if tipo_movimiento == "entrada":
                nuevo_stock = stock_actual + cantidad
            else:
                if stock_actual < cantidad:
                    raise ValueError(f"Stock insuficiente (disponible: {stock_actual}, solicitado: {cantidad}).")
                nuevo_stock = stock_actual - cantidad

            cursor.execute("UPDATE repuestos SET stock = %s WHERE id = %s;", (nuevo_stock, repuesto_id))
            cursor.execute(
                """
                INSERT INTO movimientos_almacen (repuesto_id, tipo_movimiento, cantidad, orden_id, tecnico_responsable)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (repuesto_id, tipo_movimiento, cantidad, orden_id, tecnico_responsable),
            )
            mov_id = cursor.fetchone()[0]
        conexion.commit()
    return mov_id


def consultar_inventario() -> list[dict]:
    """Devuelve todos los repuestos con su stock y precio de venta."""
    sql = """
        SELECT id, referencia, nombre, categoria, stock, valor_venta, ubicacion
        FROM repuestos
        ORDER BY nombre ASC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "referencia": f[1],
            "nombre": f[2],
            "categoria": f[3],
            "stock": f[4],
            "valor_venta": float(f[5]),
            "ubicacion": f[6],
        }
        for f in filas
    ]


if __name__ == "__main__":
    try:
        rid = registrar_repuesto(
            referencia="FRE-001",
            nombre="Pastillas de freno delanteras",
            categoria="Frenos",
            proveedor="Repuestos del Llano",
            precio_compra=85000,
            ganancia=35000,
            stock=10,
            ubicacion="Estante A-2",
        )
        print(f"Repuesto creado con ID: {rid}")
        mov_id = registrar_movimiento(
            repuesto_id=rid,
            tipo_movimiento="salida_orden",
            cantidad=1,
            orden_id=1,
            tecnico_responsable="Administrador",
        )
        print(f"Movimiento #{mov_id} registrado.")
    except Exception as e:
        print(f"Nota (puede que la referencia ya exista): {e}")

    print("Inventario:", consultar_inventario())