# Esto es un comentario: Python lo ignora, sirve solo para nosotros.
# "import" trae una herramienta ya fabricada para hablar con PostgreSQL.
import psycopg

# Guardamos los datos de conexión en "variables" (cajas con nombre).
direccion = "localhost"   # Significa "este mismo computador"
puerto = "5432"           # La extensión telefónica de PostgreSQL en Docker
base_datos = "taller_ee"
usuario = "taller_admin"
clave = "taller_clave_123"

print("Intentando conectar con el archivador PostgreSQL...")

# "try" significa: intenta hacer esto; si algo falla, salta a "except".
try:
    conexion = psycopg.connect(
        host=direccion,
        port=puerto,
        dbname=base_datos,
        user=usuario,
        password=clave,
    )
    # Si llegamos aquí, la conexión fue exitosa
    cursor = conexion.cursor()
    cursor.execute("SELECT current_database(), current_user;")
    resultado = cursor.fetchone()

    print("¡Conexión exitosa!")
    print("Base de datos conectada:", resultado[0])
    print("Usuario conectado:", resultado[1])

    conexion.close()
except Exception as error:
    print("Algo falló al conectar:", error)
    