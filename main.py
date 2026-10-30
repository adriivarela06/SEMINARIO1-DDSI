"""
main.py - Programa principal de la practica DDSI (Seminario 1).
 
Menu principal:
  1. Borrar y crear tablas, e insertar el stock inicial
  2. Dar de alta nuevo pedido (con control de transacciones)
  3. Mostrar contenido de las tablas
  4. Salir
 
Requiere: connect.py, esquema.py y transacciones.py en la misma carpeta.
"""
 
import getpass
import sys
 
from connect import conectar_oracle, cerrar_conexion, probar_sesion_activa
from esquema import (
    borrar_tablas,
    crear_tablas,
    insertar_stock_inicial,
    mostrar_estado_bd,
)
from transacciones import (
    iniciar_pedido,
    anadir_detalle,
    eliminar_detalles,
    cancelar_pedido,
    finalizar_pedido,
)
 
 
def mostrar_menu_principal():
    print("\n===== MENU PRINCIPAL =====")
    print("1. Borrar y crear tablas (con stock inicial)")
    print("2. Dar de alta nuevo pedido")
    print("3. Mostrar contenido de las tablas")
    print("4. Salir")
 
 
def mostrar_menu_pedido():
    print("\n--- Gestion del pedido ---")
    print("1. Añadir detalle de producto")
    print("2. Eliminar todos los detalles de producto")
    print("3. Cancelar pedido")
    print("4. Finalizar pedido")
 
 
def gestionar_pedido(conexion, cursor):
    """
    Flujo completo de alta de un pedido.
    La transaccion empieza con el INSERT en Pedido (dentro de iniciar_pedido),
    que tambien establece el SAVEPOINT sp_cabecera_insertada.
    Termina con COMMIT (opcion 4) o con ROLLBACK (opcion 3).
    """
    cpedido = iniciar_pedido(cursor)
    if cpedido is None:
        conexion.rollback()  # por si quedo algo a medias
        return
 
    while True:
        mostrar_menu_pedido()
        opcion = input("Elige una opcion: ").strip()
 
        if opcion == "1":
            anadir_detalle(cursor, cpedido)
            mostrar_estado_bd(cursor)
 
        elif opcion == "2":
            eliminar_detalles(cursor)  # ROLLBACK TO sp_cabecera_insertada
            mostrar_estado_bd(cursor)
 
        elif opcion == "3":
            cancelar_pedido(conexion)  # ROLLBACK completo
            mostrar_estado_bd(cursor)
            return
 
        elif opcion == "4":
            finalizar_pedido(conexion)  # COMMIT
            return
 
        else:
            print("Opcion no valida.")
 
 
def main():
    print("=== Gestion de pedidos - DDSI ===")
    usuario = input("Usuario: ").strip()
    password = getpass.getpass("Contraseña: ")
 
    conexion = conectar_oracle(usuario, password)
    if conexion is None:
        sys.exit(1)
 
    cursor = conexion.cursor()
    try:
        probar_sesion_activa(cursor)
 
        while True:
            mostrar_menu_principal()
            opcion = input("Elige una opcion: ").strip()
 
            if opcion == "1":
                borrar_tablas(cursor)
                crear_tablas(cursor)
                insertar_stock_inicial(conexion, cursor)
 
            elif opcion == "2":
                gestionar_pedido(conexion, cursor)
 
            elif opcion == "3":
                mostrar_estado_bd(cursor)
 
            elif opcion == "4":
                break
 
            else:
                print("Opcion no valida.")
    finally:
        # Cierra cursor y conexion (con rollback preventivo)
        cerrar_conexion(conexion, cursor)
        print("Programa terminado.")
 
 
if __name__ == "__main__":
    main()
