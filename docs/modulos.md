# Documentación de Módulos (Monolito Modular)

Cada carpeta dentro de `app/` representa un área independiente del taller que comparte la conexión a PostgreSQL desde `app/compartido/`.

1. **`app/compartido`:** Conexión a PostgreSQL y creación inicial de las 8 tablas.
2. **`app/usuarios`:** Registro seguro (contraseñas protegidas con PBKDF2-SHA256) e inicio de sesión para los 5 roles.
3. **`app/recepcion`:** Registro de clientes, vehículos/equipos, creación de órdenes de servicio y consulta de órdenes activas.
4. **`app/tecnico`:** Asignación de técnico, cambio de estados, detalle del trabajo, recomendaciones, fotos y notas.
5. **`app/almacen`:** Inventario de repuestos, cálculo de valor de venta, entradas de proveedor y salidas a órdenes o mostrador.
6. **`app/cliente`:** Consulta de estado e historial por placa, visualización de fotos y chat con el taller.
7. **`app/admin`:** Indicadores mensuales, desempeño de técnicos, ingresos por tipo de equipo/vehículo y buscador general de órdenes por cliente o placa.