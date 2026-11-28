-- 1. Usuarios del sistema (roles: admin, recepcion, tecnico, almacen, cliente)
CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(120) UNIQUE NOT NULL,
    clave_hash TEXT NOT NULL,
    rol VARCHAR(20) NOT NULL CHECK (rol IN ('admin', 'recepcion', 'tecnico', 'almacen', 'cliente')),
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Clientes
CREATE TABLE IF NOT EXISTS clientes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    documento VARCHAR(30) UNIQUE NOT NULL,
    telefono VARCHAR(20) NOT NULL,
    correo VARCHAR(120),
    direccion VARCHAR(150),
    usuario_id INT REFERENCES usuarios(id) ON DELETE SET NULL,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Vehículos
CREATE TABLE IF NOT EXISTS vehiculos (
    id SERIAL PRIMARY KEY,
    cliente_id INT NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
    placa VARCHAR(15) UNIQUE NOT NULL,
    marca VARCHAR(50) NOT NULL,
    modelo VARCHAR(50) NOT NULL,
    anio INT,
    color VARCHAR(30),
    kilometraje INT DEFAULT 0
);

-- 4. Órdenes de servicio (Recepción + Técnico)
CREATE TABLE IF NOT EXISTS ordenes_servicio (
    id SERIAL PRIMARY KEY,
    vehiculo_id INT NOT NULL REFERENCES vehiculos(id) ON DELETE RESTRICT,
    recepcionista_id INT REFERENCES usuarios(id) ON DELETE SET NULL,
    tecnico_id INT REFERENCES usuarios(id) ON DELETE SET NULL,
    estado VARCHAR(25) NOT NULL DEFAULT 'recibido'
        CHECK (estado IN ('recibido', 'diagnostico', 'en_reparacion', 'esperando_repuestos', 'listo', 'entregado')),
    motivo_ingreso TEXT NOT NULL,
    diagnostico TEXT,
    fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_entrega_estimada TIMESTAMP,
    fecha_entrega_real TIMESTAMP
);

-- 5. Mano de obra / servicios aplicados a una orden
CREATE TABLE IF NOT EXISTS servicios_orden (
    id SERIAL PRIMARY KEY,
    orden_id INT NOT NULL REFERENCES ordenes_servicio(id) ON DELETE CASCADE,
    descripcion VARCHAR(200) NOT NULL,
    costo_mano_obra NUMERIC(12, 2) NOT NULL DEFAULT 0
);

-- 6. Inventario de almacén
CREATE TABLE IF NOT EXISTS repuestos (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(40) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    stock_actual INT NOT NULL DEFAULT 0 CHECK (stock_actual >= 0),
    stock_minimo INT NOT NULL DEFAULT 2,
    precio_compra NUMERIC(12, 2) NOT NULL DEFAULT 0,
    precio_venta NUMERIC(12, 2) NOT NULL DEFAULT 0
);

-- 7. Repuestos usados en cada orden
CREATE TABLE IF NOT EXISTS repuestos_orden (
    id SERIAL PRIMARY KEY,
    orden_id INT NOT NULL REFERENCES ordenes_servicio(id) ON DELETE CASCADE,
    repuesto_id INT NOT NULL REFERENCES repuestos(id) ON DELETE RESTRICT,
    cantidad INT NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(12, 2) NOT NULL
);
-- 8. Citas programadas (Recepción / Cliente)
CREATE TABLE IF NOT EXISTS citas (
    id SERIAL PRIMARY KEY,
    cliente_id INT NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
    vehiculo_id INT REFERENCES vehiculos(id) ON DELETE SET NULL,
    fecha_cita TIMESTAMP NOT NULL,
    motivo VARCHAR(200) NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'pendiente'
        CHECK (estado IN ('pendiente', 'confirmada', 'atendida', 'cancelada')),
    observaciones TEXT,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. Facturas (1 por cada orden de servicio)
CREATE TABLE IF NOT EXISTS facturas (
    id SERIAL PRIMARY KEY,
    orden_id INT UNIQUE NOT NULL REFERENCES ordenes_servicio(id) ON DELETE RESTRICT,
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