# ==========================================
# SISTEMA DE FERRETERIA
# Programacion Orientada a Objetos
# ==========================================

import json
import os

# ---------- CLASE PRODUCTO ----------

class Producto:
    def __init__(self, codigo, nombre, categoria, precio, stock):
        self.codigo = codigo
        self.nombre = nombre
        self.categoria = categoria
        self.precio = precio
        self.stock = stock

    def mostrar_datos(self):
        print("\n---------------------------")
        print(f"Codigo: {self.codigo}")
        print(f"Nombre: {self.nombre}")
        print(f"Categoria: {self.categoria}")
        print(f"Precio: L. {self.precio:.2f}")
        print(f"Stock: {self.stock}")
        print("---------------------------")

    def actualizar_stock(self, cantidad):
        self.stock += cantidad


# ---------- CLASE USUARIO ----------

class Usuario:
    def __init__(self, nombre, password=""):
        self.nombre = nombre
        self.password = password

    def mostrar_info(self):
        print(f"Usuario: {self.nombre}")


# ---------- HERENCIA ----------

class Administrador(Usuario):
    def __init__(self, nombre, password=""):
        super().__init__(nombre, password)

    def mostrar_info(self):
        print(f"Administrador: {self.nombre}")


class Cajero(Usuario):
    def __init__(self, nombre, password=""):
        super().__init__(nombre, password)

    def mostrar_info(self):
        print(f"Cajero: {self.nombre}")


class Cliente(Usuario):
    def __init__(self, nombre, password=""):
        super().__init__(nombre, password)

    def mostrar_info(self):
        print(f"Cliente: {self.nombre}")


# ---------- CLASE VENTA ----------

class Venta:
    ISV = 0.15

    def __init__(self, producto, cantidad):
        self.producto = producto
        self.cantidad = cantidad
        self.subtotal = producto.precio * cantidad
        self.impuesto = self.subtotal * Venta.ISV
        self.total = self.subtotal + self.impuesto

    def mostrar_factura(self):
        print("\n========== FACTURA ==========")
        print(f"Producto : {self.producto.nombre}")
        print(f"Cantidad : {self.cantidad}")
        print(f"Precio U.: L. {self.producto.precio:.2f}")
        print(f"Subtotal : L. {self.subtotal:.2f}")
        print(f"ISV 15%  : L. {self.impuesto:.2f}")
        print(f"TOTAL    : L. {self.total:.2f}")
        print("=============================")


# ---------- CLASE FERRETERIA ----------

class Ferreteria:
    def __init__(self):
        self.data_file = os.path.join(os.path.dirname(__file__), "ferreteria_data.json")
        self.productos = []
        self.ventas = []
        self.usuarios = []
        self.cargar_datos()

    def cargar_datos(self):
        if not os.path.exists(self.data_file):
            self._inicializar_datos()
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as archivo:
                data = json.load(archivo)

            self.productos = [
                Producto(
                    prod["codigo"],
                    prod["nombre"],
                    prod["categoria"],
                    prod["precio"],
                    prod["stock"]
                )
                for prod in data.get("productos", [])
            ]

            self.usuarios = []
            for usuario in data.get("usuarios", []):
                nombre = usuario.get("nombre")
                password = usuario.get("password", "")
                tipo = usuario.get("tipo")
                if tipo == "Administrador":
                    self.usuarios.append(Administrador(nombre, password))
                elif tipo == "Cajero":
                    self.usuarios.append(Cajero(nombre, password))
                else:
                    self.usuarios.append(Cliente(nombre, password))

            self.ventas = []
            for venta_data in data.get("ventas", []):
                prod_data = venta_data.get("producto", {})
                producto = self.buscar_producto(prod_data.get("codigo"))
                if producto is None:
                    producto = Producto(
                        prod_data.get("codigo", ""),
                        prod_data.get("nombre", ""),
                        prod_data.get("categoria", ""),
                        prod_data.get("precio", 0.0),
                        0
                    )

                venta = Venta(producto, venta_data.get("cantidad", 0))
                venta.subtotal = venta_data.get("subtotal", venta.subtotal)
                venta.impuesto = venta_data.get("impuesto", venta.impuesto)
                venta.total = venta_data.get("total", venta.total)
                self.ventas.append(venta)
        except (json.JSONDecodeError, IOError):
            print("No se pudo cargar la información guardada. Se usarán los datos predeterminados.")
            self._inicializar_datos()

    def guardar_datos(self):
        data = {
            "productos": [
                {
                    "codigo": producto.codigo,
                    "nombre": producto.nombre,
                    "categoria": producto.categoria,
                    "precio": producto.precio,
                    "stock": producto.stock,
                }
                for producto in self.productos
            ],
            "usuarios": [
                {
                    "nombre": usuario.nombre,
                    "password": usuario.password,
                    "tipo": "Administrador" if isinstance(usuario, Administrador)
                            else "Cajero" if isinstance(usuario, Cajero)
                            else "Cliente",
                }
                for usuario in self.usuarios
            ],
            "ventas": [
                {
                    "producto": {
                        "codigo": venta.producto.codigo,
                        "nombre": venta.producto.nombre,
                        "categoria": venta.producto.categoria,
                        "precio": venta.producto.precio,
                    },
                    "cantidad": venta.cantidad,
                    "subtotal": venta.subtotal,
                    "impuesto": venta.impuesto,
                    "total": venta.total,
                }
                for venta in self.ventas
            ],
        }

        with open(self.data_file, "w", encoding="utf-8") as archivo:
            json.dump(data, archivo, indent=4, ensure_ascii=False)

    def _inicializar_datos(self):
        self.productos = [
            Producto("001", "Martillo", "Herramientas", 150, 20),
            Producto("002", "Pintura Blanca", "Pinturas", 350, 15),
            Producto("003", "Cemento", "Materiales", 220, 30),
        ]
        self.usuarios = [
            Administrador("admin", "admin123"),
            Cajero("cajero", "cajero123"),
            Cliente("cliente", "cliente123"),
        ]
        self.ventas = []
        self.guardar_datos()

    def producto_a_dict(self, producto):
        return {
            "codigo": producto.codigo,
            "nombre": producto.nombre,
            "categoria": producto.categoria,
            "precio": producto.precio,
            "stock": producto.stock,
        }

    def usuario_a_dict(self, usuario):
        return {
            "nombre": usuario.nombre,
            "tipo": "Administrador" if isinstance(usuario, Administrador)
                    else "Cajero" if isinstance(usuario, Cajero)
                    else "Cliente",
        }

    def buscar_usuario(self, nombre, tipo=None):
        for usuario in self.usuarios:
            if usuario.nombre == nombre and (tipo is None or usuario.__class__.__name__ == tipo):
                return usuario
        return None

    def autenticar_usuario(self, nombre, password, tipo):
        usuario = self.buscar_usuario(nombre, tipo)
        return usuario is not None and usuario.password == password

    def agregar_usuario_datos(self, nombre, password, tipo):
        if self.buscar_usuario(nombre) is not None:
            raise ValueError("Ya existe un usuario con ese nombre.")

        if tipo == "Administrador":
            usuario = Administrador(nombre, password)
        elif tipo == "Cajero":
            usuario = Cajero(nombre, password)
        elif tipo == "Cliente":
            usuario = Cliente(nombre, password)
        else:
            raise ValueError("Tipo de usuario invalido.")

        self.usuarios.append(usuario)
        self.guardar_datos()
        return usuario

    def venta_a_dict(self, venta):
        return {
            "producto": self.producto_a_dict(venta.producto),
            "cantidad": venta.cantidad,
            "subtotal": venta.subtotal,
            "impuesto": venta.impuesto,
            "total": venta.total,
        }

    def get_productos(self):
        return [self.producto_a_dict(producto) for producto in self.productos]

    def get_usuarios(self):
        return [self.usuario_a_dict(usuario) for usuario in self.usuarios]

    def get_ventas(self):
        return [self.venta_a_dict(venta) for venta in self.ventas]

    def agregar_producto_datos(self, codigo, nombre, categoria, precio, stock):
        if self.buscar_producto(codigo) is not None:
            raise ValueError("Ya existe un producto con ese codigo.")

        producto = Producto(codigo, nombre, categoria, precio, stock)
        self.productos.append(producto)
        self.guardar_datos()
        return producto

    def actualizar_stock_producto(self, codigo, cantidad):
        producto = self.buscar_producto(codigo)
        if producto is None:
            raise ValueError("Producto no encontrado.")

        producto.actualizar_stock(cantidad)
        self.guardar_datos()
        return producto

    def registrar_venta_producto(self, codigo, cantidad):
        producto = self.buscar_producto(codigo)
        if producto is None:
            raise ValueError("Producto no encontrado.")

        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        if cantidad > producto.stock:
            raise ValueError("Stock insuficiente.")

        producto.stock -= cantidad
        venta = Venta(producto, cantidad)
        self.ventas.append(venta)
        self.guardar_datos()
        return venta

    def reporte_ventas_dict(self):
        total_general = sum(venta.total for venta in self.ventas)
        return {
            "ventas": [self.venta_a_dict(venta) for venta in self.ventas],
            "total_general": total_general,
        }

    # -------------------------
    # PRODUCTOS
    # -------------------------

    def agregar_producto(self):
        print("\n=== AGREGAR PRODUCTO ===")

        codigo = input("Codigo: ")
        nombre = input("Nombre: ")
        categoria = input("Categoria: ")
        precio = float(input("Precio: "))
        stock = int(input("Stock inicial: "))

        try:
            self.agregar_producto_datos(codigo, nombre, categoria, precio, stock)
            print("Producto agregado correctamente.")
        except ValueError as exc:
            print(exc)

    def mostrar_inventario(self):

        if len(self.productos) == 0:
            print("No hay productos registrados.")
            return

        print("\n===== INVENTARIO =====")

        for producto in self.productos:
            producto.mostrar_datos()

    def buscar_producto(self, codigo):

        for producto in self.productos:
            if producto.codigo == codigo:
                return producto

        return None

    def entrada_inventario(self):

        codigo = input("Codigo del producto: ")

        try:
            cantidad = int(input("Cantidad a agregar: "))
            self.actualizar_stock_producto(codigo, cantidad)
            print("Inventario actualizado.")
        except ValueError as exc:
            print(exc)

    # -------------------------
    # VENTAS
    # -------------------------

    def registrar_venta(self):

        codigo = input("Codigo del producto: ")
        cantidad = int(input("Cantidad a vender: "))

        try:
            venta = self.registrar_venta_producto(codigo, cantidad)
            print("Venta realizada con exito.")
            venta.mostrar_factura()
        except ValueError as exc:
            print(exc)

    # -------------------------
    # REPORTES
    # -------------------------

    def reporte_ventas(self):

        if len(self.ventas) == 0:
            print("No existen ventas registradas.")
            return

        total_general = 0

        print("\n===== REPORTE DE VENTAS =====")

        for venta in self.ventas:

            print(
                f"{venta.producto.nombre} | "
                f"Cantidad: {venta.cantidad} | "
                f"Total: L. {venta.total:.2f}"
            )

            total_general += venta.total

        print("\n---------------------------")
        print(f"TOTAL VENDIDO: L. {total_general:.2f}")
        print("---------------------------")

    # -------------------------
    # USUARIOS
    # -------------------------

    def agregar_usuario(self):

        print("\n1. Administrador")
        print("2. Cajero")

        opcion = input("Seleccione tipo: ")
        nombre = input("Nombre: ")
        password = input("Contraseña: ")

        tipo = "Administrador" if opcion == "1" else "Cajero" if opcion == "2" else None

        if tipo is None:
            print("Opcion invalida.")
            return

        try:
            self.agregar_usuario_datos(nombre, password, tipo)
            print("Usuario registrado correctamente.")
        except ValueError as exc:
            print(exc)

    def mostrar_usuarios(self):

        if len(self.usuarios) == 0:
            print("No hay usuarios registrados.")
            return

        print("\n===== USUARIOS =====")

        for usuario in self.usuarios:
            usuario.mostrar_info()

    # -------------------------
    # MENU
    # -------------------------

    def menu(self):

        while True:

            print("\n")
            print("===================================")
            print("      SISTEMA DE FERRETERIA")
            print("===================================")
            print("1. Agregar producto")
            print("2. Mostrar inventario")
            print("3. Buscar producto")
            print("4. Registrar venta")
            print("5. Entrada de inventario")
            print("6. Reporte de ventas")
            print("7. Registrar usuario")
            print("8. Mostrar usuarios")
            print("9. Salir")
            print("===================================")

            opcion = input("Seleccione una opcion: ")

            if opcion == "1":
                self.agregar_producto()

            elif opcion == "2":
                self.mostrar_inventario()

            elif opcion == "3":

                codigo = input("Codigo del producto: ")

                producto = self.buscar_producto(codigo)

                if producto:
                    producto.mostrar_datos()
                else:
                    print("Producto no encontrado.")

            elif opcion == "4":
                self.registrar_venta()

            elif opcion == "5":
                self.entrada_inventario()

            elif opcion == "6":
                self.reporte_ventas()

            elif opcion == "7":
                self.agregar_usuario()

            elif opcion == "8":
                self.mostrar_usuarios()

            elif opcion == "9":
                print("Gracias por utilizar el sistema.")
                break

            else:
                print("Opcion invalida.")


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

if __name__ == "__main__":
    ferreteria = Ferreteria()
    ferreteria.menu()


