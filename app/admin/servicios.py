from app.compartido.conexion import obtener_conexion


def resumen_general() -> dict:
    """Calcula los indicadores principales para el panel del Administrador."""
    sql = """
        SELECT
            COUNT(*) FILTER (WHERE estado <> 'entregado') AS activas,
            COUNT(*) FILTER (WHERE estado = 'entregado' AND DATE(fecha_entrega) = CURRENT_DATE) AS entregadas_hoy,
            COUNT(*) FILTER (WHERE tecnico_id IS NULL AND estado <> 'entregado') AS sin_tecnico,
            COUNT(*) FILTER (WHERE DATE_TRUNC('month', fecha_ingreso) = DATE_TRUNC('month', CURRENT_DATE)) AS ingresadas_mes,
            COUNT(*) FILTER (WHERE estado = 'entregado' AND DATE_TRUNC('month', fecha_entrega) = DATE_TRUNC('month', CURRENT_DATE)) AS entregadas_mes
        FROM ordenes_servicio;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            f = cursor.fetchone()

    return {
        "activas": f[0],
        "entregadas_hoy": f[1],
        "sin_tecnico": f[2],
        "ingresadas_mes": f[3],
        "entregadas_mes": f[4],
    }


def desempeno_tecnicos_mes() -> list[dict]:
    """Cuenta cuántas órdenes atendió y entregó cada técnico en el mes actual."""
    sql = """
        SELECT u.nombre,
               COUNT(o.id) AS total_asignadas,
               COUNT(o.id) FILTER (WHERE o.estado = 'entregado') AS entregadas
        FROM usuarios u
        LEFT JOIN ordenes_servicio o
            ON o.tecnico_id = u.id
            AND DATE_TRUNC('month', o.fecha_ingreso) = DATE_TRUNC('month', CURRENT_DATE)
        WHERE u.rol = 'tecnico' AND u.activo = TRUE
        GROUP BY u.id, u.nombre
        ORDER BY entregadas DESC, total_asignadas DESC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            filas = cursor.fetchall()

    return [
        {"tecnico": f[0], "total_asignadas": f[1], "entregadas": f[2]}
        for f in filas
    ]


def ingresos_por_tipo_mes() -> list[dict]:
    """Agrupa los ingresos del mes por tipo (vehículo, moto, alternador, etc.)."""
    sql = """
        SELECT v.tipo, COUNT(o.id) AS cantidad
        FROM ordenes_servicio o
        JOIN vehiculos_equipos v ON v.id = o.vehiculo_id
        WHERE DATE_TRUNC('month', o.fecha_ingreso) = DATE_TRUNC('month', CURRENT_DATE)
        GROUP BY v.tipo
        ORDER BY cantidad DESC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            filas = cursor.fetchall()

    return [{"tipo": f[0], "cantidad": f[1]} for f in filas]


def buscar_ordenes(filtro: str = "") -> list[dict]:
    """Lista todas las órdenes permitiendo buscar por nombre de cliente o por placa."""
    termino = f"%{filtro.strip()}%"
    sql = """
        SELECT o.id, o.codigo_orden, o.estado, o.fecha_ingreso,
               v.tipo, v.marca, v.placa,
               c.nombre_propietario,
               COALESCE(u.nombre, 'Sin asignar') AS tecnico
        FROM ordenes_servicio o
        JOIN vehiculos_equipos v ON v.id = o.vehiculo_id
        JOIN clientes c ON c.id = v.cliente_id
        LEFT JOIN usuarios u ON u.id = o.tecnico_id
        WHERE c.nombre_propietario ILIKE %s OR COALESCE(v.placa, '') ILIKE %s
        ORDER BY o.fecha_ingreso DESC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (termino, termino))
            filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "codigo_orden": f[1],
            "estado": f[2],
            "fecha_ingreso": str(f[3]),
            "tipo": f[4],
            "marca": f[5],
            "placa": f[6],
            "cliente": f[7],
            "tecnico": f[8],
        }
        for f in filas
    ]


if __name__ == "__main__":
    print("Resumen general:", resumen_general())
    print("Ingresos por tipo:", ingresos_por_tipo_mes())
    print("Desempeño técnicos:", desempeno_tecnicos_mes())
    print("Buscar 'ABC':", buscar_ordenes("ABC"))