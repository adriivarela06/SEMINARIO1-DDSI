from datetime import datetime
import oracledb

def iniciar_pedido(cursor):
    """
    Pide los datos de la cabecera y crea el savepoint principal.
    """
    try:
        cpedido = int(input("Introduce el código del pedido (Cpedido): "))
        ccliente = int(input("Introduce el código del cliente (Ccliente): "))
        
        # Usamos el datetime de Python en lugar del SYSDATE de Oracle para 
        # asegurarnos de coger nuestra hora local real y evitar desfases del servidor.
        fecha_actual = datetime.now()
        
        cursor.execute(
            "INSERT INTO Pedido (Cpedido, Ccliente, Fecha_pedido) VALUES (:1, :2, :3)",
            (cpedido, ccliente, fecha_actual)
        )
        
        # Punto de guardado clave. Si luego queremos vaciar el carrito (eliminar detalles),
        # hacemos rollback a este punto para mantener el pedido vivo en la BD.
        cursor.execute("SAVEPOINT sp_cabecera_insertada")
        print(f"Pedido {cpedido} iniciado correctamente. Savepoint 'sp_cabecera_insertada' establecido.")
        
        return cpedido
        
    except ValueError:
        print("Error: Los códigos deben ser numéricos.")
        return None
    except oracledb.Error as e:
        print(f"Error de base de datos al iniciar el pedido: {e}")
        return None

def anadir_detalle(cursor, cpedido):
    """
    Añade productos manejando la concurrencia y los stocks.
    """
    if cpedido is None:
        print("No hay un pedido activo.")
        return

    try:
        cproducto = int(input("Introduce el código del producto: "))
        cantidad_pedida = int(input("Introduce la cantidad: "))
        
        if cantidad_pedida <= 0:
            print("Error: La cantidad debe ser mayor que cero.")
            return
        
        # Guardamos el estado antes de meter este producto concreto. Así si falla 
        # (ej. clave duplicada) deshacemos esto sin perder lo que ya hubiera en la cesta.
        cursor.execute("SAVEPOINT sp_antes_detalle")
        
        # El FOR UPDATE es importantísimo: bloquea la fila del producto en la tabla Stock.
        # Evita condiciones de carrera si dos usuarios compran el mismo producto a la vez.
        cursor.execute("SELECT Cantidad FROM Stock WHERE Cproducto = :1 FOR UPDATE", (cproducto,))
        resultado = cursor.fetchone()
        
        if not resultado:
            print("Error: El producto no existe en el stock.")
            cursor.execute("ROLLBACK TO sp_antes_detalle")
            return
            
        stock_actual = resultado[0]
        
        if stock_actual >= cantidad_pedida:
            cursor.execute(
                "UPDATE Stock SET Cantidad = Cantidad - :1 WHERE Cproducto = :2",
                (cantidad_pedida, cproducto)
            )
            
            cursor.execute(
                "INSERT INTO Detalle_Pedido (Cpedido, Cproducto, Cantidad) VALUES (:1, :2, :3)",
                (cpedido, cproducto, cantidad_pedida)
            )
            
            print(f"Detalle añadido con éxito: {cantidad_pedida} unidades del producto {cproducto}.")
        else:
            print(f"Stock insuficiente. Stock actual disponible: {stock_actual}")
            cursor.execute("ROLLBACK TO sp_antes_detalle")
            
    except ValueError:
        print("Error: Los valores introducidos deben ser numéricos.")
        
    except oracledb.Error as e:
        cursor.execute("ROLLBACK TO sp_antes_detalle")
        
        error_obj, = e.args
        # Controlamos la restricción ORA-00001 (Unique constraint) por si intentan meter el mismo producto 2 veces
        if error_obj.code == 1:
            print("Error: Este producto ya ha sido añadido a este pedido.")
        else:
            print(f"Error de base de datos al añadir el detalle. Operación cancelada: {e}")

def eliminar_detalles(cursor):
    """
    Borra el carrito pero mantiene el pedido.
    """
    try:
        # Volvemos al momento exacto en el que insertamos la cabecera. 
        # Oracle restaura los stocks automáticamente.
        cursor.execute("ROLLBACK TO sp_cabecera_insertada")
        print("Detalles eliminados. El pedido sigue activo en este menú.")
    except oracledb.Error as e:
        print(f"Error al eliminar detalles: {e}")

def cancelar_pedido(conexion):
    """
    Aborta todo el pedido.
    """
    try:
        # Rollback sin savepoint revienta la transacción entera (detalles y cabecera)
        conexion.rollback()
        print("Pedido cancelado. Volviendo al menú principal.")
    except oracledb.Error as e:
        print(f"Error al cancelar el pedido: {e}")

def finalizar_pedido(conexion):
    """
    Cierra la transacción y guarda.
    """
    try:
        # El COMMIT hace que los cambios sean definitivos en el servidor
        conexion.commit()
        print("Pedido finalizado y guardado. Volviendo al menú principal.")
    except oracledb.Error as e:
        print(f"Error al finalizar el pedido: {e}")
