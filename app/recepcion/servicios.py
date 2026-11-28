from app.compartido.conexion import obtener_conexion


def registrar_cliente(
    nombre_propietario: str,
    telefono: str,
    direccion: str | None = None,
    ciudad: str | None = None,
    usuario_id: int | None = None,
) -> int:
    """Registra un cliente nuevo y devuelve su ID."""
    sql = """
        INSERT INTO clientes (usuario_id, nombre_propietario, telefono, direccion, ciudad)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (usuario_id, nombre_propietario, telefono, direccion, ciudad))
            cliente_id = cursor.fetchone()[0]
        conexion.commit()
    return cliente_id


def registrar_vehiculo(
    cliente_id: int,
    tipo: str,
    marca: str,
    placa: str | None = None,
    lugar_matricula: str | None = None,
    color: str | None = None,
) -> int:
    """Registra un vehículo o equipo asociado a un cliente y devuelve su ID."""
    placa_limpia = placa.upper().strip() if placa else None
    sql = """
        INSERT INTO vehiculos_equipos (cliente_id, tipo, marca, placa, lugar_matricula, color)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (cliente_id, tipo, marca, placa_limpia, lugar_matricula, color))
            vehiculo_id = cursor.fetchone()[0]
        conexion.commit()
    return vehiculo_id


def crear_orden_servicio(
    codigo_orden: str,
    vehiculo_id: int,
    fallo_informado: str,
    kilometraje: int | None = None,
    tecnico_id: int | None = None,
) -> int:
    """Abre una orden de servicio en estado 'recibido' y devuelve su ID."""
    sql = """
        INSERT INTO ordenes_servicio (codigo_orden, vehiculo_id, tecnico_id, kilometraje, fallo_informado)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (codigo_orden.upper().strip(), vehiculo_id, tecnico_id, kilometraje, fallo_informado))
            orden_id = cursor.fetchone()[0]
        conexion.commit()
    return orden_id


def listar_ordenes_activas() -> list[dict]:
    """Devuelve las órdenes que aún no han sido entregadas."""
    sql = """
        SELECT o.id, o.codigo_orden, o.estado, o.fallo_informado,
               v.marca, v.placa, c.nombre_propietario, c.telefono
        FROM ordenes_servicio o
        JOIN vehiculos_equipos v ON v.id = o.vehiculo_id
        JOIN clientes c ON c.id = v.cliente_id
        WHERE o.estado <> 'entregado'
        ORDER BY o.fecha_ingreso DESC;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "codigo_orden": f[1],
            "estado": f[2],
            "fallo_informado": f[3],
            "marca": f[4],
            "placa": f[5],
            "cliente": f[6],
            "telefono": f[7],
        }
        for f in filas
    ]
def listar_tecnicos() -> list[dict]:
    """Devuelve los usuarios activos con rol técnico para poder asignarlos."""
    sql = "SELECT id, nombre FROM usuarios WHERE rol = 'tecnico' AND activo = TRUE ORDER BY nombre ASC;"
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            filas = cursor.fetchall()
    return [{"id": f[0], "nombre": f[1]} for f in filas]



if __name__ == "__main__":
    try:
        cid = registrar_cliente("Carlos Pérez", "3105551234", "Calle 10 #5-20", "Yopal")
        vid = registrar_vehiculo(cid, "Camioneta", "Toyota", "ABC123", "Yopal", "Blanco")
        oid = crear_orden_servicio("ORD-001", vid, "Ruido en frenos delanteros", 45200)
        print(f"Cliente {cid}, Vehículo {vid}, Orden {oid} creados.")
    except Exception as e:
        print(f"Nota (puede que la placa u orden ya existan): {e}")

    print("Órdenes activas:", listar_ordenes_activas())
