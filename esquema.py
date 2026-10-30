from datetime import datetime, date
import oracledb

def borrar_tablas(cursor):
    """
    Borra las tablas de la base de datos si existen.
    El borrado se hace en el orden correcto usando CASCADE CONSTRAINTS
    para evitar conflictos con las claves foráneas.
    """
    tablas = ['Detalle_Pedido', 'Pedido', 'Stock']
    print("\n--- Borrando tablas ---")
    for tabla in tablas:
        try:
            cursor.execute(f"DROP TABLE {tabla} CASCADE CONSTRAINTS")
            print(f"Tabla {tabla} borrada correctamente.")
        except oracledb.DatabaseError as e:
            error_obj, = e.args
            # ORA-00942: la tabla o vista no existe (es normal si es la primera ejecución)
            if error_obj.code == 942:
                print(f"La tabla {tabla} no existe. Se omite el borrado.")
            else:
                print(f"Error al borrar {tabla}: {e}")

def crear_tablas(cursor):
    """
    Crea las tablas Stock, Pedido y Detalle_Pedido 
    especificadas en las especificaciones de la práctica.
    """
    print("\n--- Creando tablas ---")
    try:
        # Tabla Stock
        cursor.execute("""
            CREATE TABLE Stock (
                Cproducto NUMBER PRIMARY KEY,
                Cantidad NUMBER
            )
        """)
        print("Tabla Stock creada.")

        # Tabla Pedido
        cursor.execute("""
            CREATE TABLE Pedido (
                Cpedido NUMBER PRIMARY KEY,
                Ccliente NUMBER,
                Fecha_pedido DATE
            )
        """)
        print("Tabla Pedido creada.")

        # Tabla Detalle_Pedido
        cursor.execute("""
            CREATE TABLE Detalle_Pedido (
                Cpedido NUMBER,
                Cproducto NUMBER,
                Cantidad NUMBER,
                PRIMARY KEY (Cpedido, Cproducto),
                FOREIGN KEY (Cpedido) REFERENCES Pedido(Cpedido),
                FOREIGN KEY (Cproducto) REFERENCES Stock(Cproducto)
            )
        """)
        print("Tabla Detalle_Pedido creada.")
    except oracledb.DatabaseError as e:
        print(f"Error al crear las tablas: {e}")

def insertar_stock_inicial(conexion, cursor):
    """
    Inserta 10 tuplas predefinidas en la tabla Stock.
    Realiza un COMMIT al finalizar.
    """
    print("\n--- Insertando stock inicial ---")
    tuplas = [
        (1, 100),
        (2, 50),
        (3, 200),
        (4, 15),
        (5, 75),
        (6, 0),
        (7, 150),
        (8, 20),
        (9, 300),
        (10, 5)
    ]
    
    try:
        cursor.executemany("INSERT INTO Stock (Cproducto, Cantidad) VALUES (:1, :2)", tuplas)
        conexion.commit()
        print("10 tuplas insertadas correctamente en la tabla Stock.")
    except oracledb.DatabaseError as e:
        conexion.rollback()
        print(f"Error al insertar el stock inicial: {e}")

def mostrar_estado_bd(cursor):
    """
    Consulta y muestra el contenido actual de todas las tablas de la BD.
    Aplica formato DD/MM/AAAA HH:MM:SS si el campo contiene una fecha.
    """
    print("\n=== ESTADO ACTUAL DE LA BASE DE DATOS ===")
    tablas = ['Stock', 'Pedido', 'Detalle_Pedido']
    
    for tabla in tablas:
        print(f"\n--- Contenido de {tabla} ---")
        try:
            cursor.execute(f"SELECT * FROM {tabla}")
            filas = cursor.fetchall()
            
            if not filas:
                print("(La tabla está vacía)")
            else:
                # Obtener los nombres de las columnas dinámicamente
                columnas = [col[0] for col in cursor.description]
                print(" | ".join(columnas))
                print("-" * 45)
                for fila in filas:
                    # Formatear la fecha para incluir horas, minutos y segundos
                    fila_formateada = [
                        valor.strftime("%d/%m/%Y %H:%M:%S") if isinstance(valor, (datetime, date)) else str(valor)
                        for valor in fila
                    ]
                    print(" | ".join(fila_formateada))
        except oracledb.DatabaseError as e:
            print(f"Error al consultar la tabla {tabla}: {e}")
            
    print("\n=========================================\n")
