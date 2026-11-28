from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.admin.servicios import (
    buscar_ordenes,
    desempeno_tecnicos_mes,
    ingresos_por_tipo_mes,
    resumen_general,
)
from app.recepcion.servicios import (
    crear_orden_servicio,
    listar_ordenes_activas,
    listar_tecnicos,
    registrar_cliente,
    registrar_vehiculo,
)
from app.tecnico.servicios import actualizar_orden_tecnico, asignar_tecnico
from app.usuarios.servicios import crear_usuario, iniciar_sesion

app = FastAPI(title="Portal E&E Automotriz")
app.add_middleware(SessionMiddleware, secret_key="cambia_esta_clave_en_produccion_ee")
plantillas = Jinja2Templates(directory="app/web/templates")


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    if "usuario" in request.session:
        return RedirectResponse(url="/panel", status_code=303)
    return RedirectResponse(url="/login", status_code=303)


@app.get("/login", response_class=HTMLResponse)
def mostrar_login(request: Request):
    return plantillas.TemplateResponse(request, "login.html", {"error": None})


@app.post("/login", response_class=HTMLResponse)
def procesar_login(request: Request, correo: str = Form(...), clave: str = Form(...)):
    usuario = iniciar_sesion(correo, clave)
    if not usuario:
        return plantillas.TemplateResponse(
            request, "login.html", {"error": "Correo o contraseña incorrectos."}
        )
    request.session["usuario"] = usuario
    return RedirectResponse(url="/panel", status_code=303)


@app.get("/panel", response_class=HTMLResponse)
def redirigir_por_rol(request: Request):
    usuario = request.session.get("usuario")
    if not usuario:
        return RedirectResponse(url="/login", status_code=303)
    if usuario["rol"] == "admin":
        return RedirectResponse(url="/admin", status_code=303)
    if usuario["rol"] == "recepcion":
        return RedirectResponse(url="/recepcion", status_code=303)
    return plantillas.TemplateResponse(request, "panel.html", {"usuario": usuario})


@app.get("/admin", response_class=HTMLResponse)
def panel_admin(request: Request, filtro: str = "", mensaje: str = ""):
    usuario = request.session.get("usuario")
    if not usuario:
        return RedirectResponse(url="/login", status_code=303)
    if usuario["rol"] != "admin":
        return RedirectResponse(url="/panel", status_code=303)

    return plantillas.TemplateResponse(
        request,
        "admin.html",
        {
            "usuario": usuario,
            "resumen": resumen_general(),
            "tecnicos": desempeno_tecnicos_mes(),
            "tipos": ingresos_por_tipo_mes(),
            "ordenes": buscar_ordenes(filtro),
            "filtro": filtro,
            "mensaje": mensaje,
        },
    )


@app.post("/admin/usuarios")
def crear_usuario_desde_admin(
    request: Request,
    nombre: str = Form(...),
    correo: str = Form(...),
    clave: str = Form(...),
    rol: str = Form(...),
):
    usuario = request.session.get("usuario")
    if not usuario or usuario["rol"] != "admin":
        return RedirectResponse(url="/login", status_code=303)

    try:
        crear_usuario(nombre, correo, clave, rol)
        aviso = f"Usuario {nombre} ({rol}) creado correctamente."
    except Exception as error:
        aviso = f"No se pudo crear el usuario: {error}"

    return RedirectResponse(url=f"/admin?mensaje={aviso}", status_code=303)


@app.get("/recepcion", response_class=HTMLResponse)
def panel_recepcion(request: Request, mensaje: str = ""):
    usuario = request.session.get("usuario")
    if not usuario:
        return RedirectResponse(url="/login", status_code=303)
    if usuario["rol"] not in ("recepcion", "admin"):
        return RedirectResponse(url="/panel", status_code=303)

    return plantillas.TemplateResponse(
        request,
        "recepcion.html",
        {
            "usuario": usuario,
            "ordenes": listar_ordenes_activas(),
            "tecnicos": listar_tecnicos(),
            "mensaje": mensaje,
        },
    )


@app.post("/recepcion/ingreso")
def procesar_ingreso_recepcion(
    request: Request,
    codigo_orden: str = Form(...),
    nombre_propietario: str = Form(...),
    telefono: str = Form(...),
    direccion: str = Form(""),
    ciudad: str = Form(""),
    tipo: str = Form(...),
    marca: str = Form(...),
    placa: str = Form(""),
    lugar_matricula: str = Form(""),
    color: str = Form(""),
    kilometraje: str = Form(""),
    tecnico_id: str = Form(""),
    fallo_informado: str = Form(...),
):
    usuario = request.session.get("usuario")
    if not usuario or usuario["rol"] not in ("recepcion", "admin"):
        return RedirectResponse(url="/login", status_code=303)

    try:
        km = int(kilometraje) if kilometraje.strip() else None
        tec = int(tecnico_id) if tecnico_id.strip() else None
        cid = registrar_cliente(nombre_propietario, telefono, direccion or None, ciudad or None)
        vid = registrar_vehiculo(cid, tipo, marca, placa or None, lugar_matricula or None, color or None)
        crear_orden_servicio(codigo_orden, vid, fallo_informado, km, tec)
        aviso = f"Orden {codigo_orden.upper()} registrada correctamente."
    except Exception as error:
        aviso = f"Error al registrar ingreso: {error}"

    return RedirectResponse(url=f"/recepcion?mensaje={aviso}", status_code=303)


@app.post("/recepcion/actualizar")
def actualizar_desde_recepcion(
    request: Request,
    orden_id: int = Form(...),
    tecnico_id: str = Form(""),
    estado: str = Form(...),
):
    usuario = request.session.get("usuario")
    if not usuario or usuario["rol"] not in ("recepcion", "admin"):
        return RedirectResponse(url="/login", status_code=303)

    if tecnico_id.strip():
        asignar_tecnico(orden_id, int(tecnico_id))
    actualizar_orden_tecnico(orden_id, estado)
    return RedirectResponse(url="/recepcion?mensaje=Orden actualizada.", status_code=303)


@app.get("/salir")
def cerrar_sesion(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)