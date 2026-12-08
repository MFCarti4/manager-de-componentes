# Programa para administrar el inventario de una tienda de componentes de PC.

import sqlite3  # Permite crear y usar la base de datos local SQLite.

# Nombre del archivo de la base de datos (se crea solo si no existe).
NOMBRE_BD = "inventario_pc.db"

# Conexion y cursor globales para usar la base de datos en todas las funciones.
conexion = sqlite3.connect(NOMBRE_BD)
cursor = conexion.cursor()

# Variable global con el nombre del administrador que inicio sesion.
administrador = ""


def crear_tabla():
    # Crea la tabla componentes solo si todavia no existe.
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS componentes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            marca TEXT NOT NULL,
            precio REAL NOT NULL,
            cantidad INTEGER NOT NULL
        )
        """
    )
    conexion.commit()


def pedir_texto(mensaje):
    # Repite la pregunta hasta que el usuario escriba algo (campo obligatorio).
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("Este campo es obligatorio.")


def pedir_precio(mensaje):
    # Repite la pregunta hasta recibir un precio valido (numero >= 0).
    while True:
        try:
            precio = float(input(mensaje).replace(",", "."))
        except ValueError:
            print("Precio invalido, escriba un numero. Ejemplo: 1499.90")
            continue
        if precio < 0:
            print("El precio no puede ser negativo.")
        else:
            return precio


def pedir_cantidad(mensaje):
    # Repite la pregunta hasta recibir una cantidad valida (entero >= 0).
    while True:
        try:
            cantidad = int(input(mensaje))
        except ValueError:
            print("Cantidad invalida, escriba un numero entero. Ejemplo: 10")
            continue
        if cantidad < 0:
            print("La cantidad no puede ser negativa.")
        else:
            return cantidad


def pedir_datos_componente():
    # Pide todos los datos de un componente y los devuelve juntos.
    nombre = pedir_texto("Nombre: ")
    categoria = pedir_texto("Categoria (ej. Procesador, Memoria RAM): ")
    marca = pedir_texto("Marca: ")
    precio = pedir_precio("Precio: $")
    cantidad = pedir_cantidad("Cantidad: ")
    return nombre, categoria, marca, precio, cantidad


def buscar_componente(id_componente):
    # Busca un componente por su id; devuelve None si no existe.
    cursor.execute("SELECT * FROM componentes WHERE id = ?", (id_componente,))
    return cursor.fetchone()


def registrar_componente():
    # Guarda un componente nuevo en la base de datos.
    print("\n--- Registrar componente ---")
    nombre, categoria, marca, precio, cantidad = pedir_datos_componente()

    # Los signos ? evitan inyeccion SQL al insertar los valores.
    cursor.execute(
        "INSERT INTO componentes (nombre, categoria, marca, precio, cantidad) "
        "VALUES (?, ?, ?, ?, ?)",
        (nombre, categoria, marca, precio, cantidad),
    )
    conexion.commit()
    print("Componente registrado correctamente.")


def consultar_componentes():
    # Muestra todos los componentes en forma de tabla.
    cursor.execute("SELECT * FROM componentes ORDER BY id")
    lista = cursor.fetchall()

    print("\n--- Componentes en inventario ---")
    if not lista:
        print("No hay componentes registrados.")
        return False

    print("{:<4} {:<22} {:<16} {:<12} {:>10} {:>8}".format(
        "ID", "Nombre", "Categoria", "Marca", "Precio", "Cantidad"))
    for id_c, nombre, categoria, marca, precio, cantidad in lista:
        print("{:<4} {:<22} {:<16} {:<12} {:>10.2f} {:>8}".format(
            id_c, nombre, categoria, marca, precio, cantidad))
    return True


def pedir_id():
    # Pide el id de un componente y valida que sea un numero entero.
    while True:
        try:
            return int(input("Ingrese el ID del componente: "))
        except ValueError:
            print("ID invalido, escriba un numero entero.")


def modificar_componente():
    # Cambia los datos de un componente ya registrado.
    print("\n--- Modificar componente ---")
    # Si no hay componentes, no tiene sentido continuar.
    if not consultar_componentes():
        return

    id_componente = pedir_id()
    if buscar_componente(id_componente) is None:
        print("No existe un componente con ese ID.")
        return

    print("Ingrese los nuevos datos:")
    nombre, categoria, marca, precio, cantidad = pedir_datos_componente()

    cursor.execute(
        "UPDATE componentes SET nombre = ?, categoria = ?, marca = ?, "
        "precio = ?, cantidad = ? WHERE id = ?",
        (nombre, categoria, marca, precio, cantidad, id_componente),
    )
    conexion.commit()
    print("Componente modificado correctamente.")


def eliminar_componente():
    # Elimina un componente despues de pedir confirmacion.
    print("\n--- Eliminar componente ---")
    if not consultar_componentes():
        return

    id_componente = pedir_id()
    componente = buscar_componente(id_componente)
    if componente is None:
        print("No existe un componente con ese ID.")
        return

    # Pide confirmacion antes de borrar (componente[1] es el nombre).
    confirmacion = input("Seguro que desea eliminar '" + componente[1] + "'? (s/n): ")
    if confirmacion.strip().lower() == "s":
        cursor.execute("DELETE FROM componentes WHERE id = ?", (id_componente,))
        conexion.commit()
        print("Componente eliminado correctamente.")
    else:
        print("Eliminacion cancelada.")


def mostrar_reporte():
    # Calcula el numero de productos, las unidades y el valor total del inventario.
    cursor.execute(
        "SELECT COUNT(*), COALESCE(SUM(cantidad), 0), "
        "COALESCE(SUM(precio * cantidad), 0) FROM componentes"
    )
    productos, unidades, valor_total = cursor.fetchone()

    print("\n--- Reporte del inventario ---")
    print("Numero de productos:", productos)
    print("Unidades disponibles:", unidades)
    print("Valor total del inventario: $", round(valor_total, 2))


def bienvenida():
    # Pantalla inicial: solicita el nombre del administrador.
    global administrador

    print("===== PC Component Manager =====")
    administrador = pedir_texto("Ingrese el nombre del administrador: ")
    print("Bienvenido,", administrador)


def menu():
    # Menu principal: se repite hasta que el usuario elija salir.
    while True:
        print("\n===== MENU PRINCIPAL =====")
        print("1. Registrar componente")
        print("2. Consultar componentes")
        print("3. Modificar componente")
        print("4. Eliminar componente")
        print("5. Reporte")
        print("6. Salir")

        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            registrar_componente()
        elif opcion == "2":
            consultar_componentes()
        elif opcion == "3":
            modificar_componente()
        elif opcion == "4":
            eliminar_componente()
        elif opcion == "5":
            mostrar_reporte()
        elif opcion == "6":
            print("Saliendo del programa. Hasta luego,", administrador)
            break
        else:
            print("Opcion no valida.")


# Punto de entrada: prepara la base de datos y abre el programa.
crear_tabla()
bienvenida()
menu()

# Cierra la conexion con la base de datos al terminar.
conexion.close()