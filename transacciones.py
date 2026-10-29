from datetime import date
import oracledb

def iniciar_pedido(cursor):
    """
    Captura los datos básicos del pedido (incluyendo la fecha manual), 
    lo inserta en la tabla Pedido y establece el Savepoint principal.
    """
    try:
        cpedido = int(input("Introduce el código del pedido (Cpedido): "))
        ccliente = int(input("Introduce el código del cliente (Ccliente): "))
        fecha_pedido = input("Introduce la fecha del pedido (DD/MM/AAAA): ")
        
        # Insertamos convirtiendo la cadena de texto a DATE en Oracle
        cursor.execute(
            "INSERT INTO Pedido (Cpedido, Ccliente, Fecha_pedido) VALUES (:1, :2, TO_DATE(:3, 'DD/MM/YYYY'))",
            (cpedido, ccliente, fecha_pedido)
        )
        
        # Savepoint OBLIGATORIO indicado para que funcione eliminar_detalles()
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
    Captura producto y cantidad, valida valores positivos, comprueba stock
    con bloqueo (FOR UPDATE), actualiza e inserta capturando duplicidades.
    """
    if cpedido is None:
        print("No hay un pedido activo.")
        return

    try:
        cproducto = int(input("Introduce el código del producto: "))
        cantidad_pedida = int(input("Introduce la cantidad: "))
        
        # 1. Validación de cantidades negativas o cero
        if cantidad_pedida <= 0:
            print("Error: La cantidad debe ser mayor que cero.")
            return
        
        # Guardamos el estado justo antes de intentar añadir este detalle concreto
        cursor.execute("SAVEPOINT sp_antes_detalle")
        
        # 2. Comprobar stock actual bloqueando la fila para evitar condiciones de carrera
        cursor.execute("SELECT Cantidad FROM Stock WHERE Cproducto = :1 FOR UPDATE", (cproducto,))
        resultado = cursor.fetchone()
        
        if not resultado:
            print("Error: El producto no existe en el stock.")
            cursor.execute("ROLLBACK TO sp_antes_detalle")
            return
            
        stock_actual = resultado[0]
        
        if stock_actual >= cantidad_pedida:
            # 3. Actualizar stock restando la cantidad pedida
            cursor.execute(
                "UPDATE Stock SET Cantidad = Cantidad - :1 WHERE Cproducto = :2",
                (cantidad_pedida, cproducto)
            )
            
            # 4. Insertar el registro en Detalle_Pedido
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
        # Revertimos los cambios parciales si la base de datos devuelve un error
        cursor.execute("ROLLBACK TO sp_antes_detalle")
        
        # Extraemos el código de error de Oracle
        error_obj, = e.args
        if error_obj.code == 1: # ORA-00001: restricción única violada
            print("Error: Este producto ya ha sido añadido a este pedido.")
        else:
            print(f"Error de base de datos al añadir el detalle. Operación cancelada: {e}")

def eliminar_detalles(cursor):
    """
    Elimina solo los detalles del pedido actual y restaura el stock.
    Mantiene la cabecera del pedido intacta en la base de datos.
    """
    try:
        cursor.execute("ROLLBACK TO sp_cabecera_insertada")
        print("Detalles eliminados. El pedido sigue activo en este menú.")
    except oracledb.Error as e:
        print(f"Error al eliminar detalles: {e}")

def cancelar_pedido(conexion):
    """
    Cancela el pedido completo (cabecera y detalles) y aborta la transacción.
    """
    try:
        conexion.rollback()
        print("Pedido cancelado. Volviendo al menú principal.")
    except oracledb.Error as e:
        print(f"Error al cancelar el pedido: {e}")

def finalizar_pedido(conexion):
    """
    Consolida la transacción y hace permanentes los cambios.
    """
    try:
        conexion.commit()
        print("Pedido finalizado y guardado. Volviendo al menú principal.")
    except oracledb.Error as e:
        print(f"Error al finalizar el pedido: {e}")
