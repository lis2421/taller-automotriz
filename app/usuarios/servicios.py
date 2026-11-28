import hashlib
import hmac
import secrets
from app.compartido.conexion import obtener_conexion

ROLES_VALIDOS = ("admin", "tecnico", "recepcion", "almacen", "cliente")


def encriptar_clave(clave: str) -> str:
    """Genera un hash seguro (PBKDF2-SHA256) con salt aleatorio."""
    salt = secrets.token_hex(16)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${hash_bytes.hex()}"


def verificar_clave(clave: str, clave_hash: str) -> bool:
    """Compara una contraseña en texto plano contra su hash guardado."""
    try:
        salt, hash_guardado = clave_hash.split("$", 1)
    except ValueError:
        return False
    nuevo_hash = hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return hmac.compare_digest(nuevo_hash, hash_guardado)


def crear_usuario(nombre: str, correo: str, clave: str, rol: str) -> int:
    """Registra un usuario nuevo y devuelve su ID."""
    if rol not in ROLES_VALIDOS:
        raise ValueError(f"Rol inválido. Usa uno de: {ROLES_VALIDOS}")

    clave_hash = encriptar_clave(clave)
    sql = """
        INSERT INTO usuarios (nombre, correo, clave_hash, rol)
        VALUES (%s, %s, %s, %s)
        RETURNING id;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (nombre, correo.lower().strip(), clave_hash, rol))
            usuario_id = cursor.fetchone()[0]
        conexion.commit()
    return usuario_id


def iniciar_sesion(correo: str, clave: str) -> dict | None:
    """Valida correo y contraseña. Devuelve los datos del usuario o None si falla."""
    sql = """
        SELECT id, nombre, correo, clave_hash, rol
        FROM usuarios
        WHERE correo = %s AND activo = TRUE;
    """
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (correo.lower().strip(),))
            fila = cursor.fetchone()

    if not fila:
        return None

    usuario_id, nombre, correo_bd, clave_hash, rol = fila
    if not verificar_clave(clave, clave_hash):
        return None

    return {"id": usuario_id, "nombre": nombre, "correo": correo_bd, "rol": rol}


if __name__ == "__main__":
    # Prueba rápida: crea un admin de prueba e intenta iniciar sesión
    try:
        nuevo_id = crear_usuario("Administrador", "admin@taller.com", "Admin123*", "admin")
        print(f"Usuario creado con ID: {nuevo_id}")
    except Exception as e:
        print(f"Nota al crear (puede que ya exista): {e}")

    sesion = iniciar_sesion("admin@taller.com", "Admin123*")
    print("Resultado login:", sesion)