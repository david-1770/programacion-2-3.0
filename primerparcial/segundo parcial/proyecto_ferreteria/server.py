from http.server import BaseHTTPRequestHandler, HTTPServer
from html import escape
from urllib.parse import parse_qs, quote, urlparse
import uuid

from ferreteria import Ferreteria

PORT = 8000
ferreteria = Ferreteria()
SESSIONS = {}
SESSION_COOKIE = "FERRETERIA_SESSION"


def parse_cookies(cookie_header):
    cookies = {}
    if not cookie_header:
        return cookies
    pairs = cookie_header.split(";")
    for pair in pairs:
        if "=" in pair:
            name, value = pair.strip().split("=", 1)
            cookies[name] = value
    return cookies


def get_session(handler):
    cookie_header = handler.headers.get("Cookie", "")
    cookies = parse_cookies(cookie_header)
    session_id = cookies.get(SESSION_COOKIE)
    if session_id and session_id in SESSIONS:
        return SESSIONS[session_id]
    return None


def create_session(role, username):
    session_id = uuid.uuid4().hex
    SESSIONS[session_id] = {"role": role, "user": username}
    return session_id


def render_layout(title, content):
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <title>{escape(title)}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f4f4f9; color: #333; }}
        header {{ background: #165788; color: white; padding: 20px 30px; }}
        .container {{ max-width: 1000px; margin: 20px auto; padding: 20px; background: white; border-radius: 8px; box-shadow: 0 0 16px rgba(0,0,0,.08); }}
        h1, h2 {{ margin-top: 0; }}
        table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
        table th, table td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
        table th {{ background: #165788; color: white; }}
        .message {{ margin-bottom: 20px; padding: 15px; border-radius: 6px; border: 1px solid #c4d7f5; background: #e7f0ff; color: #0b2c6c; }}
        .form-grid {{ display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); margin-bottom: 30px; }}
        .form-card {{ padding: 20px; border: 1px solid #ddd; border-radius: 8px; background: #fcfcff; }}
        .form-card h3 {{ margin-top: 0; }}
        .form-card label {{ display: block; margin-bottom: 6px; font-weight: 600; }}
        .form-card input, .form-card select {{ width: 100%; padding: 8px 10px; margin-bottom: 12px; border: 1px solid #bbb; border-radius: 4px; box-sizing: border-box; }}
        .form-card button {{ background: #165788; color: white; border: none; padding: 10px 16px; border-radius: 4px; cursor: pointer; }}
        .form-card button:hover {{ background: #0f4d79; }}
        .nav-links a {{ margin-right: 16px; color: #165788; text-decoration: none; font-weight: 700; }}
        .nav-links a:hover {{ text-decoration: underline; }}
        .session-info {{ margin-top: 10px; font-size: 0.95rem; }}
        .session-info a {{ color: #fff; text-decoration: underline; }}
    </style>
</head>
<body>
    <header>
        <div class="container">
            <h1>{escape(title)}</h1>
        </div>
    </header>
    <div class="container">
        <div class="nav-links">
            <a href="/">Inicio</a>
            <a href="/login">Iniciar sesión</a>
            <a href="/client">Cliente</a>
            <a href="/employee">Empleado</a>
        </div>
        {content}
    </div>
</body>
</html>"""


def format_currency(value):
    return f"L. {value:.2f}"


def build_products_table():
    products = ferreteria.get_productos()
    if not products:
        return "<p>No hay productos disponibles.</p>"

    rows = []
    for prod in products:
        rows.append(
            f"<tr><td>{escape(prod['codigo'])}</td>"
            f"<td>{escape(prod['nombre'])}</td>"
            f"<td>{escape(prod['categoria'])}</td>"
            f"<td>{format_currency(prod['precio'])}</td>"
            f"<td>{prod['stock']}</td></tr>"
        )
    return """<table>
        <thead>
            <tr><th>Codigo</th><th>Nombre</th><th>Categoria</th><th>Precio</th><th>Stock</th></tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>""".format(rows="\n".join(rows))


def build_sales_report():
    report = ferreteria.reporte_ventas_dict()
    if not report["ventas"]:
        return "<p>No hay ventas registradas.</p>"

    rows = []
    for venta in report["ventas"]:
        rows.append(
            f"<tr>"
            f"<td>{escape(venta['producto']['codigo'])}</td>"
            f"<td>{escape(venta['producto']['nombre'])}</td>"
            f"<td>{venta['cantidad']}</td>"
            f"<td>{format_currency(venta['total'])}</td>"
            f"</tr>"
        )
    return """<table>
        <thead>
            <tr><th>Codigo</th><th>Nombre</th><th>Cantidad</th><th>Total</th></tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    <p><strong>Total Vendido:</strong> {total}</p>""".format(rows="\n".join(rows), total=format_currency(report["total_general"]))


def build_users_table():
    users = ferreteria.get_usuarios()
    if not users:
        return "<p>No hay usuarios registrados.</p>"

    rows = []
    for user in users:
        rows.append(f"<tr><td>{escape(user['nombre'])}</td><td>{escape(user['tipo'])}</td></tr>")
    return """<table>
        <thead>
            <tr><th>Nombre</th><th>Tipo</th></tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>""".format(rows="\n".join(rows))


def render_home(message=None):
    message_html = f"<div class=\"message\">{escape(message)}</div>" if message else ""
    content = f"""
        {message_html}
        <p>El sistema de ferreteria ahora ofrece dos interfaces web:</p>
        <ul>
            <li><strong>Cliente:</strong> puede ver productos disponibles y realizar compras luego de iniciar sesión.</li>
            <li><strong>Empleado:</strong> puede agregar productos, actualizar stock, registrar ventas y administrar usuarios luego de iniciar sesión.</li>
        </ul>
        <p>Use el enlace <strong>Iniciar sesión</strong> para autenticarse antes de acceder a la vista correspondiente.</p>
    """
    return render_layout("Ferreteria Web", content)


def render_login(message=None, next_path="/"):
    message_html = f"<div class=\"message\">{escape(message)}</div>" if message else ""
    content = f"""
        {message_html}
        <h2>Iniciar sesión</h2>
        <p>Ingrese sus credenciales para acceder como cliente o empleado.</p>
        <div class=\"form-card\">
            <form method=\"post\" action=\"/login\">
                <input type=\"hidden\" name=\"action\" value=\"login\" />
                <input type=\"hidden\" name=\"next\" value=\"{escape(next_path)}\" />
                <label for=\"user_type\">Tipo de usuario</label>
                <select id=\"user_type\" name=\"user_type\">
                    <option value=\"Cliente\">Cliente</option>
                    <option value=\"Administrador\">Administrador</option>
                    <option value=\"Cajero\">Cajero</option>
                </select>
                <label for=\"username\">Nombre de usuario</label>
                <input id=\"username\" name=\"username\" required />
                <label for=\"password\">Contraseña</label>
                <input id=\"password\" name=\"password\" type=\"password\" required />
                <button type=\"submit\">Ingresar</button>
            </form>
        </div>
    """
    return render_layout("Iniciar sesión - Ferreteria", content)


def render_client(message=None, username=None):
    message_html = f"<div class=\"message\">{escape(message)}</div>" if message else ""
    content = f"""
        {message_html}
        <h2>Version Cliente</h2>
        <p>Bienvenido, {escape(username)}. En esta vista puede ver productos disponibles y comprar online.</p>
        {build_products_table()}
        <div class=\"form-card\">
            <h3>Realizar compra</h3>
            <form method=\"post\">
                <input type=\"hidden\" name=\"action\" value=\"buy\" />
                <label for=\"product_code\">Codigo de producto</label>
                <input id=\"product_code\" name=\"product_code\" required />
                <label for=\"quantity\">Cantidad</label>
                <input id=\"quantity\" name=\"quantity\" type=\"number\" min=\"1\" required />
                <button type=\"submit\">Comprar</button>
            </form>
        </div>
        <p><a href=\"/logout\">Cerrar sesión</a></p>
    """
    return render_layout("Cliente - Ferreteria", content)


def render_employee(message=None, username=None, role=None):
    message_html = f"<div class=\"message\">{escape(message)}</div>" if message else ""
    content = f"""
        {message_html}
        <h2>Version Empleado</h2>
        <p>Bienvenido, {escape(username)} ({escape(role)}). En esta vista puede administrar el inventario, registrar ventas y administrar usuarios.</p>
        <h3>Inventario</h3>
        {build_products_table()}
        <div class=\"form-grid\">
            <div class=\"form-card\">
                <h3>Agregar producto</h3>
                <form method=\"post\">
                    <input type=\"hidden\" name=\"action\" value=\"add_product\" />
                    <label for=\"codigo\">Codigo</label>
                    <input id=\"codigo\" name=\"codigo\" required />
                    <label for=\"nombre\">Nombre</label>
                    <input id=\"nombre\" name=\"nombre\" required />
                    <label for=\"categoria\">Categoria</label>
                    <input id=\"categoria\" name=\"categoria\" required />
                    <label for=\"precio\">Precio</label>
                    <input id=\"precio\" name=\"precio\" type=\"number\" step=\"0.01\" min=\"0\" required />
                    <label for=\"stock\">Stock inicial</label>
                    <input id=\"stock\" name=\"stock\" type=\"number\" min=\"0\" required />
                    <button type=\"submit\">Agregar producto</button>
                </form>
            </div>
            <div class=\"form-card\">
                <h3>Actualizar stock</h3>
                <form method=\"post\">
                    <input type=\"hidden\" name=\"action\" value=\"restock\" />
                    <label for=\"stock_code\">Codigo de producto</label>
                    <input id=\"stock_code\" name=\"stock_code\" required />
                    <label for=\"stock_quantity\">Cantidad a agregar</label>
                    <input id=\"stock_quantity\" name=\"stock_quantity\" type=\"number\" required />
                    <button type=\"submit\">Actualizar stock</button>
                </form>
            </div>
            <div class=\"form-card\">
                <h3>Registrar venta</h3>
                <form method=\"post\">
                    <input type=\"hidden\" name=\"action\" value=\"sell\" />
                    <label for=\"sell_code\">Codigo de producto</label>
                    <input id=\"sell_code\" name=\"sell_code\" required />
                    <label for=\"sell_quantity\">Cantidad</label>
                    <input id=\"sell_quantity\" name=\"sell_quantity\" type=\"number\" min=\"1\" required />
                    <button type=\"submit\">Registrar venta</button>
                </form>
            </div>
            <div class=\"form-card\">
                <h3>Registrar usuario</h3>
                <form method=\"post\">
                    <input type=\"hidden\" name=\"action\" value=\"register_user\" />
                    <label for=\"user_name\">Nombre</label>
                    <input id=\"user_name\" name=\"user_name\" required />
                    <label for=\"user_password\">Contraseña</label>
                    <input id=\"user_password\" name=\"user_password\" type=\"password\" required />
                    <label for=\"user_type\">Tipo de usuario</label>
                    <select id=\"user_type\" name=\"user_type\">
                        <option value=\"Administrador\">Administrador</option>
                        <option value=\"Cajero\">Cajero</option>
                        <option value=\"Cliente\">Cliente</option>
                    </select>
                    <button type=\"submit\">Registrar usuario</button>
                </form>
            </div>
        </div>
        <h3>Reporte de ventas</h3>
        {build_sales_report()}
        <h3>Usuarios registrados</h3>
        {build_users_table()}
        <p><a href=\"/logout\">Cerrar sesión</a></p>
    """
    return render_layout("Empleado - Ferreteria", content)


class FerreteriaRequestHandler(BaseHTTPRequestHandler):
    def _send_html(self, html_text):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html_text.encode("utf-8"))

    def _redirect(self, location, set_cookie=None, clear_cookie=False):
        self.send_response(303)
        if set_cookie is not None:
            self.send_header("Set-Cookie", f"{SESSION_COOKIE}={set_cookie}; HttpOnly; Path=/")
        elif clear_cookie:
            self.send_header("Set-Cookie", f"{SESSION_COOKIE}=; Max-Age=0; Path=/")
        self.send_header("Location", location)
        self.end_headers()

    def do_GET(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        query = parse_qs(parsed_url.query)
        message = query.get("message", [""])[0]
        next_path = query.get("next", ["/"])[0]
        session = get_session(self)

        if path == "/":
            self._send_html(render_home(message))
        elif path == "/login":
            self._send_html(render_login(message, next_path))
        elif path == "/logout":
            self._redirect("/", clear_cookie=True)
        elif path == "/client":
            if session is None or session.get("role") != "Cliente":
                self._redirect(f"/login?next=/client&message={quote('Debe iniciar sesion como cliente')}")
            else:
                self._send_html(render_client(message, session.get("user")))
        elif path == "/employee":
            if session is None or session.get("role") not in ["Administrador", "Cajero"]:
                self._redirect(f"/login?next=/employee&message={quote('Debe iniciar sesion como empleado')}")
            else:
                self._send_html(render_employee(message, session.get("user"), session.get("role")))
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("Página no encontrada".encode("utf-8"))

    def do_POST(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        params = parse_qs(body)
        action = params.get("action", [""])[0]
        message = ""
        set_cookie = None
        session = get_session(self)

        try:
            if path == "/login" and action == "login":
                user_type = params.get("user_type", [""])[0]
                username = params.get("username", [""])[0]
                password = params.get("password", [""])[0]
                next_path = params.get("next", ["/"])[0]
                if ferreteria.autenticar_usuario(username, password, user_type):
                    set_cookie = create_session(user_type, username)
                    target = "/employee" if user_type in ["Administrador", "Cajero"] else "/client"
                    self._redirect(f"{target}?message={quote('Sesion iniciada correctamente')}", set_cookie=set_cookie)
                    return
                message = "Usuario o contraseña incorrectos."
                self._redirect(f"/login?next={quote(next_path)}&message={quote(message)}")
                return
            elif path == "/client" and action == "buy":
                if session is None or session.get("role") != "Cliente":
                    self._redirect(f"/login?next=/client&message={quote('Debe iniciar sesion como cliente')}")
                    return
                product_code = params.get("product_code", [""])[0]
                quantity = int(params.get("quantity", ["0"])[0])
                ferreteria.registrar_venta_producto(product_code, quantity)
                message = "Compra realizada con exito."
            elif path == "/employee":
                if session is None or session.get("role") not in ["Administrador", "Cajero"]:
                    self._redirect(f"/login?next=/employee&message={quote('Debe iniciar sesion como empleado')}")
                    return
                if action == "add_product":
                    ferreteria.agregar_producto_datos(
                        params.get("codigo", [""])[0],
                        params.get("nombre", [""])[0],
                        params.get("categoria", [""])[0],
                        float(params.get("precio", ["0"])[0]),
                        int(params.get("stock", ["0"])[0]),
                    )
                    message = "Producto agregado correctamente."
                elif action == "restock":
                    ferreteria.actualizar_stock_producto(
                        params.get("stock_code", [""])[0],
                        int(params.get("stock_quantity", ["0"])[0]),
                    )
                    message = "Stock actualizado correctamente."
                elif action == "sell":
                    ferreteria.registrar_venta_producto(
                        params.get("sell_code", [""])[0],
                        int(params.get("sell_quantity", ["0"])[0]),
                    )
                    message = "Venta registrada correctamente."
                elif action == "register_user":
                    ferreteria.agregar_usuario_datos(
                        params.get("user_name", [""])[0],
                        params.get("user_password", [""])[0],
                        params.get("user_type", [""])[0],
                    )
                    message = "Usuario registrado correctamente."
                else:
                    message = "Accion invalida."
            else:
                message = "Ruta o accion invalida."
        except ValueError as exc:
            message = str(exc)
        except Exception:
            message = "Ocurrio un error interno."

        redirect_path = path if path in ["/client", "/employee"] else "/"
        if set_cookie:
            self._redirect(f"{redirect_path}?message={quote(message)}", set_cookie=set_cookie)
        else:
            self._redirect(f"{redirect_path}?message={quote(message)}")


def run_server():
    server = HTTPServer(("", PORT), FerreteriaRequestHandler)
    print(f"Servidor en http://localhost:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
