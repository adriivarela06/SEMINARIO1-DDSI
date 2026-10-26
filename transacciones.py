import oracledb

# =====================================================================
# AVISO PARA ADRIÁN: 
# Para que la función eliminar_detalles() funcione correctamente, 
# tu código debe ejecutar la siguiente instrucción exacta:
# cursor.execute("SAVEPOINT sp_cabecera_insertada")
# Hazlo justo después del INSERT en la tabla Pedido y ANTES de 
# insertar cualquier producto en Detalle-Pedido.
# =====================================================================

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
