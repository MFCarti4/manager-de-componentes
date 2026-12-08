
import sqlite3  # Permite crear y usar la base de datos local SQLite.
from datetime import datetime  # Obtiene la fecha actual de cada venta.

conexion = sqlite3.connect("inventario_pc.db")
cursor = conexion.cursor()

empleadoa = ""

empleados = {
    6767: "hugo",
    1001: "kanye",
    9116: "tyler"
}

articulos = {
    1: ("Memoria RAM", 7000),
    2: ("Procesador", 4000),
    3: ("Tarjeta madre", 2000),
    4: ("Tarjeta de video", 13000),
    5: ("Fuente de poder", 800),
    6: ("Gabinete", 1200),
    7: ("Almacenamiento", 3400)
}

META_POR_ARTICULO = 1


def crear_tabla():
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            empleado TEXT NOT NULL,
            articulo TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            total INTEGER NOT NULL
        )
        """
    )
    conexion.commit()


def fecha_hoy():
    return datetime.now().strftime("%Y-%m-%d")


def menuprincipal():
    global empleadoa

    while True:
        print("\n1. ingresar empleado")
        print("2. salir")
        opcionprincipal = input("Seleccione una opcion: ").strip()

        if opcionprincipal == "1":
            while True:
                try:
                    empleadon = int(input("Ingrese el numero de empleado: "))
                except ValueError:
                    print("Escriba solo numeros.")
                    continue
                if empleadon in empleados:
                    empleadoa = empleados[empleadon]
                    print("Bienvenido:", empleadoa)
                    return True
                print("Empleado no encontrado, intente de nuevo.")

        elif opcionprincipal == "2":
            print("Saliendo del programa. Hasta luego!")
            return False

        else:
            print("Opcion no valida.")


def registrar_venta():
    print("\n--- Registrar venta ---")
    for numero, (nombre, precio) in articulos.items():
        print(numero, "-", nombre, "($" + str(precio) + ")")

    try:
        numero = int(input("Seleccione el articulo: "))
    except ValueError:
        print("Escriba un numero valido.")
        return
    if numero not in articulos:
        print("Articulo no valido.")
        return

    try:
        cantidad = int(input("Cantidad vendida: "))
    except ValueError:
        print("Escriba un numero entero.")
        return
    if cantidad <= 0:
        print("La cantidad debe ser mayor a cero.")
        return

    nombre, precio = articulos[numero]
    total = precio * cantidad

    cursor.execute(
        "INSERT INTO ventas (fecha, empleado, articulo, cantidad, total) "
        "VALUES (?, ?, ?, ?, ?)",
        (fecha_hoy(), empleadoa, nombre, cantidad, total),
    )
    conexion.commit()
    print("Venta registrada:", cantidad, "x", nombre)
    print("Total de la venta: $", total)


def ventas_hoy():
    cursor.execute(
        "SELECT empleado, articulo, cantidad, total FROM ventas "
        "WHERE fecha = ? ORDER BY id",
        (fecha_hoy(),),
    )
    lista = cursor.fetchall()

    print("\n--- Ventas de hoy (" + fecha_hoy() + ") ---")
    if not lista:
        print("Todavia no hay ventas hoy.")
        return

    suma = 0
    for empleado, articulo, cantidad, total in lista:
        print(empleado, "-", articulo, "x", cantidad, "= $", total)
        suma += total
    print("Total vendido hoy: $", suma)


def avance_meta():
    print("\n--- Meta diaria: vender 1 de cada articulo ---")
    cumplidos = 0
    falta_dinero = 0

    for nombre, precio in articulos.values():
        cursor.execute(
            "SELECT COALESCE(SUM(cantidad), 0) FROM ventas "
            "WHERE fecha = ? AND articulo = ?",
            (fecha_hoy(), nombre),
        )
        vendidas = cursor.fetchone()[0]

        if vendidas >= META_POR_ARTICULO:
            cumplidos += 1
            print(nombre, ": vendidas", vendidas, "- CUMPLIDO")
        else:
            falta_dinero += precio * (META_POR_ARTICULO - vendidas)
            print(nombre, ": vendidas", vendidas, "- FALTA", META_POR_ARTICULO - vendidas)

    print("Articulos cumplidos:", cumplidos, "de", len(articulos))
    print("Articulos que faltan:", len(articulos) - cumplidos)
    if cumplidos == len(articulos):
        print("Meta diaria cumplida!")
    else:
        print("Valor que falta para la meta: $", falta_dinero)


def ventas_por_empleado():
    print("\n--- Ventas por empleado (hoy) ---")
    for nombre in empleados.values():
        cursor.execute(
            "SELECT COALESCE(SUM(cantidad), 0), COALESCE(SUM(total), 0) "
            "FROM ventas WHERE fecha = ? AND empleado = ?",
            (fecha_hoy(), nombre),
        )
        unidades, total = cursor.fetchone()
        print(nombre, ": unidades", unidades, "- total $", total)


def total_historico():
    cursor.execute("SELECT COALESCE(SUM(cantidad), 0), COALESCE(SUM(total), 0) FROM ventas")
    unidades, total = cursor.fetchone()
    print("\n--- Total historico ---")
    print("Unidades vendidas:", unidades)
    print("Dinero vendido: $", total)


def menu():
    while True:
        print("\n1. Registrar venta")
        print("2. Ver ventas de hoy")
        print("3. Avance de la meta diaria")
        print("4. Ventas por empleado (hoy)")
        print("5. Total historico")
        print("6. Cerrar sesion")

        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            registrar_venta()
        elif opcion == "2":
            ventas_hoy()
        elif opcion == "3":
            avance_meta()
        elif opcion == "4":
            ventas_por_empleado()
        elif opcion == "5":
            total_historico()
        elif opcion == "6":
            print("Sesion cerrada. Hasta luego,", empleadoa)
            break
        else:
            print("Opcion no valida.")


crear_tabla()
while menuprincipal():
    menu()

conexion.close()