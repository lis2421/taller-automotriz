from app.compartido.conexion import obtener_conexion

ESTADOS_VALIDOS = ("recibido", "diagnostico", "en_proceso", "listo", "entregado")


def asignar_tecnico(orden_id: int, tecnico_id: int) -> None:
    """Asigna un usuario con rol técnico a una orden de servicio."""
    sql = "UPDATE ordenes_servicio SET tecnico_id = %s WHERE id = %s;"
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (tecnico_id, orden_id))
        conexion.commit()


def actualizar_orden_tecnico(
    orden_id: int,
    estado: str,
    detalle_trabajo: str | None = None,
    recomendaciones: str | None = None,
) -> None:
    """Actualiza el estado y los detalles técnicos de una orden."""
    if estado not in ESTADOS_VALIDOS:
        raise ValueError(f"Estado inválido. Usa uno de: {ESTADOS_VALIDOS}")

    sql = """
        UPDATE ordenes_servicio
        SET estado = %s,
            detalle_trabajo = COALESCE(%s, detalle_trabajo),
            recomendaciones = COALESCE(%s, recomendaciones),
            fecha_entrega = CASE WHEN %s = 'entregado' THEN CURRENT_TIMESTAMP ELSE fecha_entrega END
        WHERE id = %s;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (estado, detalle_trabajo, recomendaciones, estado, orden_id))
        conexion.commit()


def agregar_mensaje_orden(orden_id: int, usuario_id: int, mensaje: str) -> int:
    """Agrega una nota o mensaje en el historial de la orden."""
    sql = """
        INSERT INTO mensajes_orden (orden_id, usuario_id, mensaje)
        VALUES (%s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (orden_id, usuario_id, mensaje))
            mensaje_id = cursor.fetchone()[0]
        conexion.commit()
    return mensaje_id


def registrar_foto_orden(orden_id: int, ruta_imagen: str, descripcion: str | None = None) -> int:
    """Guarda la ruta de una foto asociada a la orden."""
    sql = """
        INSERT INTO fotos_orden (orden_id, ruta_imagen, descripcion)
        VALUES (%s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (orden_id, ruta_imagen, descripcion))
            foto_id = cursor.fetchone()[0]
        conexion.commit()
    return foto_id


def listar_ordenes_tecnico(tecnico_id: int) -> list[dict]:
    """Lista las órdenes asignadas a un técnico que aún no se han entregado."""
    sql = """
        SELECT o.id, o.codigo_orden, o.estado, o.fallo_informado, v.marca, v.placa
        FROM ordenes_servicio o
        JOIN vehiculos_equipos v ON v.id = o.vehiculo_id
        WHERE o.tecnico_id = %s AND o.estado <> 'entregado'
        ORDER BY o.fecha_ingreso ASC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (tecnico_id,))
            filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "codigo_orden": f[1],
            "estado": f[2],
            "fallo_informado": f[3],
            "marca": f[4],
            "placa": f[5],
        }
        for f in filas
    ]
def obtener_orden_por_id(orden_id: int) -> dict | None:
    """Trae la información completa de una orden para mostrarla en el panel."""
    sql = """
        SELECT o.id, o.codigo_orden, o.estado, o.fallo_informado,
               COALESCE(o.detalle_trabajo, ''), COALESCE(o.recomendaciones, ''),
               v.marca, v.placa, v.tipo, c.nombre_propietario
        FROM ordenes_servicio o
        JOIN vehiculos_equipos v ON v.id = o.vehiculo_id
        JOIN clientes c ON c.id = v.cliente_id
        WHERE o.id = %s;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (orden_id,))
            f = cursor.fetchone()
    if not f:
        return None
    return {
        "id": f[0],
        "codigo_orden": f[1],
        "estado": f[2],
        "fallo_informado": f[3],
        "detalle_trabajo": f[4],
        "recomendaciones": f[5],
        "marca": f[6],
        "placa": f[7],
        "tipo": f[8],
        "cliente": f[9],
    }


if __name__ == "__main__":
    # Prueba rápida sobre la orden 1 y el usuario 1 que ya creaste
    asignar_tecnico(orden_id=1, tecnico_id=1)
    actualizar_orden_tecnico(
        orden_id=1,
        estado="en_proceso",
        detalle_trabajo="Revisión de frenos: pastillas delanteras desgastadas.",
        recomendaciones="Cambiar pastillas delanteras y rectificar discos.",
    )
    msg_id = agregar_mensaje_orden(orden_id=1, usuario_id=1, mensaje="Iniciando cambio de pastillas.")
    print(f"Mensaje #{msg_id} agregado. Órdenes del técnico 1:", listar_ordenes_tecnico(1))
    