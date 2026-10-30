import sys
import getpass
import oracledb

# Configuración del servidor de la ETSIIT
DB_HOST = "oracle0.ugr.es"
DB_PORT = 1521
DB_SERVICE_NAME = "practbd"

def conectar_oracle(usuario, password):
    """
    Establece la conexión con el servidor Oracle de la ETSIIT.
    """
    try:
        dsn = f"{DB_HOST}:{DB_PORT}/{DB_SERVICE_NAME}"
        conexion = oracledb.connect(
            user=usuario,
            password=password,
            dsn=dsn
        )
        
        # Desactivamos el autocommit por defecto. 
        # Esto es vital para poder usar COMMIT y ROLLBACK manualmente en los pedidos.
        conexion.autocommit = False
        
        print("\nConexion establecida con exito en el servidor Oracle.")
        return conexion

    except oracledb.Error as error:
        print(f"\nError al conectar a Oracle: {error}")
        return None

def cerrar_conexion(conexion, cursor=None):
    """
    Cierra el cursor y la conexión de forma segura.
    """
    try:
        if cursor:
            cursor.close()
            print("Cursor cerrado.")
            
        if conexion:
            # Hacemos un rollback preventivo por si el programa casca o se cierra
            # a mitad de una transacción, para no dejar la BD inconsistente.
            conexion.rollback()  
            conexion.close()
            print("Conexion a Oracle cerrada correctamente.")
            
    except oracledb.Error as error:
        print(f"Error al cerrar la conexion: {error}")

def probar_sesion_activa(cursor):
    """
    Consulta sencilla para verificar que la sesión está viva.
    """
    cursor.execute("SELECT USER, TO_CHAR(SYSDATE, 'YYYY-MM-DD HH24:MI:SS') FROM DUAL")
    usuario_actual, fecha_hora = cursor.fetchone()
    print(f"\n[BD Oracle] Usuario activo: {usuario_actual} | Fecha/Hora del servidor: {fecha_hora}")
