from app.compartido.conexion import obtener_conexion


def consultar_estado_por_placa(placa: str) -> list[dict]:
    """Busca las órdenes de un vehículo usando su placa."""
    sql = """
        SELECT o.id, o.codigo_orden, o.estado, o.fallo_informado,
               o.detalle_trabajo, o.recomendaciones, o.fecha_ingreso,
               v.marca, v.color, v.tipo, u.nombre AS tecnico
        FROM ordenes_servicio o
        JOIN vehiculos_equipos v ON v.id = o.vehiculo_id
        LEFT JOIN usuarios u ON u.id = o.tecnico_id
        WHERE v.placa = %s
        ORDER BY o.fecha_ingreso DESC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (placa.upper().strip(),))
            filas = cursor.fetchall()

    return [
        {
            "orden_id": f[0],
            "codigo_orden": f[1],
            "estado": f[2],
            "fallo_informado": f[3],
            "detalle_trabajo": f[4],
            "recomendaciones": f[5],
            "fecha_ingreso": str(f[6]),
            "marca": f[7],
            "color": f[8],
            "tipo": f[9],
            "tecnico": f[10] or "Sin asignar",
        }
        for f in filas
    ]


def ver_fotos_orden(orden_id: int) -> list[dict]:
    """Devuelve las fotos que el técnico adjuntó a una orden."""
    sql = """
        SELECT id, ruta_imagen, descripcion, fecha_subida
        FROM fotos_orden
        WHERE orden_id = %s
        ORDER BY fecha_subida ASC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (orden_id,))
            filas = cursor.fetchall()

    return [
        {"id": f[0], "ruta": f[1], "descripcion": f[2], "fecha": str(f[3])}
        for f in filas
    ]


def ver_chat_orden(orden_id: int) -> list[dict]:
    """Devuelve todos los mensajes del chat de una orden en orden cronológico."""
    sql = """
        SELECT m.id, u.nombre, u.rol, m.mensaje, m.fecha_hora
        FROM mensajes_orden m
        JOIN usuarios u ON u.id = m.usuario_id
        WHERE m.orden_id = %s
        ORDER BY m.fecha_hora ASC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (orden_id,))
            filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "autor": f[1],
            "rol": f[2],
            "mensaje": f[3],
            "fecha_hora": str(f[4]),
        }
        for f in filas
    ]


def enviar_mensaje_cliente(orden_id: int, usuario_id: int, mensaje: str) -> int:
    """Permite al cliente escribir un mensaje en el chat de su orden."""
    sql = """
        INSERT INTO mensajes_orden (orden_id, usuario_id, mensaje)
        VALUES (%s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (orden_id, usuario_id, mensaje.strip()))
            msg_id = cursor.fetchone()[0]
        conexion.commit()
    return msg_id


if __name__ == "__main__":
    ordenes = consultar_estado_por_placa("ABC123")
    print("Estado e historial de ABC123:", ordenes)
    if ordenes:
        orden_id = ordenes[0]["orden_id"]
        print("Fotos:", ver_fotos_orden(orden_id))
        print("Chat:", ver_chat_orden(orden_id))
        