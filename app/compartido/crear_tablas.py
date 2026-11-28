from app.compartido.conexion import obtener_conexion


def crear_todas_las_tablas():
    # Aquí guardamos las órdenes para crear cada tabla si todavía no existe.
    instrucciones_sql = """
    CREATE TABLE IF NOT EXISTS usuarios (
        id SERIAL PRIMARY KEY,
        nombre VARCHAR(120) NOT NULL,
        correo VARCHAR(120) UNIQUE NOT NULL,
        clave_hash TEXT NOT NULL,
        rol VARCHAR(20) NOT NULL CHECK (rol IN ('admin', 'tecnico', 'recepcion', 'almacen', 'cliente')),
        activo BOOLEAN DEFAULT TRUE,
        fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS clientes (
        id SERIAL PRIMARY KEY,
        usuario_id INTEGER REFERENCES usuarios(id),
        nombre_propietario VARCHAR(120) NOT NULL,
        telefono VARCHAR(30) NOT NULL,
        direccion VARCHAR(180),
        ciudad VARCHAR(80)
    );

    CREATE TABLE IF NOT EXISTS vehiculos_equipos (
        id SERIAL PRIMARY KEY,
        cliente_id INTEGER NOT NULL REFERENCES clientes(id),
        tipo VARCHAR(50) NOT NULL,
        marca VARCHAR(80) NOT NULL,
        placa VARCHAR(20) UNIQUE,
        lugar_matricula VARCHAR(80),
        color VARCHAR(40)
    );

    CREATE TABLE IF NOT EXISTS ordenes_servicio (
        id SERIAL PRIMARY KEY,
        codigo_orden VARCHAR(30) UNIQUE NOT NULL,
        vehiculo_id INTEGER NOT NULL REFERENCES vehiculos_equipos(id),
        tecnico_id INTEGER REFERENCES usuarios(id),
        kilometraje INTEGER,
        fallo_informado TEXT NOT NULL,
        estado VARCHAR(30) NOT NULL DEFAULT 'recibido'
            CHECK (estado IN ('recibido', 'diagnostico', 'en_proceso', 'listo', 'entregado')),
        detalle_trabajo TEXT,
        recomendaciones TEXT,
        fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        fecha_entrega TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS fotos_orden (
        id SERIAL PRIMARY KEY,
        orden_id INTEGER NOT NULL REFERENCES ordenes_servicio(id),
        ruta_imagen TEXT NOT NULL,
        descripcion VARCHAR(180),
        fecha_subida TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS repuestos (
        id SERIAL PRIMARY KEY,
        referencia VARCHAR(50) UNIQUE NOT NULL,
        nombre VARCHAR(150) NOT NULL,
        categoria VARCHAR(80) NOT NULL,
        proveedor VARCHAR(120) NOT NULL,
        ubicacion VARCHAR(80),
        stock INTEGER NOT NULL DEFAULT 0,
        precio_compra NUMERIC(12, 2) NOT NULL,
        ganancia NUMERIC(12, 2) NOT NULL,
        valor_venta NUMERIC(12, 2) NOT NULL
    );

    CREATE TABLE IF NOT EXISTS movimientos_almacen (
        id SERIAL PRIMARY KEY,
        repuesto_id INTEGER NOT NULL REFERENCES repuestos(id),
        tipo_movimiento VARCHAR(20) NOT NULL CHECK (tipo_movimiento IN ('entrada', 'salida_orden', 'venta_mostrador')),
        cantidad INTEGER NOT NULL,
        orden_id INTEGER REFERENCES ordenes_servicio(id),
        tecnico_responsable VARCHAR(120),
        fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS mensajes_orden (
        id SERIAL PRIMARY KEY,
        orden_id INTEGER NOT NULL REFERENCES ordenes_servicio(id),
        usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
        mensaje TEXT NOT NULL,
        fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS citas (
        id SERIAL PRIMARY KEY,
        cliente_id INTEGER NOT NULL REFERENCES clientes(id),
        vehiculo_id INTEGER REFERENCES vehiculos_equipos(id),
        fecha_cita TIMESTAMP NOT NULL,
        motivo VARCHAR(200) NOT NULL,
        estado VARCHAR(20) NOT NULL DEFAULT 'pendiente'
            CHECK (estado IN ('pendiente', 'confirmada', 'atendida', 'cancelada')),
        observaciones TEXT,
        fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS facturas (
        id SERIAL PRIMARY KEY,
        orden_id INTEGER UNIQUE NOT NULL REFERENCES ordenes_servicio(id),
        numero_factura VARCHAR(30) UNIQUE NOT NULL,
        subtotal_mano_obra NUMERIC(12, 2) NOT NULL DEFAULT 0,
        subtotal_repuestos NUMERIC(12, 2) NOT NULL DEFAULT 0,
        impuesto NUMERIC(12, 2) NOT NULL DEFAULT 0,
        total NUMERIC(12, 2) NOT NULL DEFAULT 0,
        metodo_pago VARCHAR(25) CHECK (metodo_pago IN ('efectivo', 'tarjeta', 'transferencia', 'otro')),
        estado_pago VARCHAR(20) NOT NULL DEFAULT 'pendiente'
            CHECK (estado_pago IN ('pendiente', 'pagada', 'anulada')),
        fecha_emision TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(instrucciones_sql)
        conexion.commit()  # "commit" en PostgreSQL significa: confirma y guarda los cambios.
        print("¡Las 8 tablas del taller se crearon correctamente!")
    finally:
        conexion.close()


if __name__ == "__main__":
    crear_todas_las_tablas()