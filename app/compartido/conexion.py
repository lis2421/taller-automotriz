import psycopg

# Esta función ("receta") abre y devuelve una conexión lista para usar.
def obtener_conexion():
    return psycopg.connect(
        host="localhost",
        port="5432",
        dbname="taller_ee",
        user="taller_admin",
        password="taller_clave_123",
    )
