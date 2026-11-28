# Mapa de la Base de Datos (Archivador)

Este documento describe cómo se organizan y conectan los datos en PostgreSQL.

## Tablas principales
1. **usuarios:** Guarda nombre, correo, contraseña encriptada y rol (`admin`, `tecnico`, `recepcion`, `almacen`, `cliente`).
2. **clientes:** Guarda nombre del propietario, teléfono, dirección y ciudad.
3. **vehiculos_equipos:** Guarda placa (si aplica), marca, color, lugar de matrícula, tipo (vehículo, moto, alternador, arranque, módulo, tablero, etc.) y a qué cliente pertenece.
4. **ordenes_servicio:** Conecta un vehículo/equipo con un técnico asignado, kilometraje de ingreso, fallo informado por el cliente, estado actual, detalle del trabajo y recomendaciones.
5. **fotos_orden:** Guarda las rutas de las imágenes adjuntadas por el técnico a cada orden.
6. **repuestos:** Inventario con referencia (ID), nombre del artículo, proveedor, ubicación en almacén, stock actual, precio de compra, ganancia y valor de venta.
7. **movimientos_almacen:** Registra entradas de proveedor y salidas (cargadas a una orden de servicio o venta por mostrador) con fecha y hora exacta.
8. **mensajes_orden:** Guarda el chat de seguimiento entre el taller (recepción/técnico) y el cliente dentro de cada orden.
