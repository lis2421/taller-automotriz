import os
import time
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.admin.servicios import (
    buscar_ordenes,
    desempeno_tecnicos_mes,
    ingresos_por_tipo_mes,
    resumen_general,
)
from app.cliente.servicios import ver_chat_orden, ver_fotos_orden
from app.recepcion.servicios import (
    crear_orden_servicio,
    listar_ordenes_activas,
    listar_tecnicos,
    registrar_cliente,
    registrar_vehiculo,
)
from app.tecnico.servicios import (
    actualizar_orden_tecnico,
    agregar_mensaje_orden,
    asignar_tecnico,
    listar_ordenes_tecnico,
    obtener_orden_por_id,
    registrar_foto_orden,
)
from app.usuarios.servicios import crear_usuario, iniciar_sesion

app = FastAPI(title="Portal E&E Automotriz")
app.add_middleware(SessionMiddleware, secret_key="cambia_esta_clave_en_produccion_ee")

# Carpeta pública para mostrar fotos subidas en el navegador
app.mount("/static", StaticFiles(directory="app/web/static"), name="static")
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
    rutas = {"admin": "/admin", "recepcion": "/recepcion", "tecnico": "/tecnico"}
    destino = rutas.get(usuario["rol"])
    if destino:
        return RedirectResponse(url=destino, status_code=303)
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


@app.get("/tecnico", response_class=HTMLResponse)
def panel_tecnico(request: Request, orden_id: int | None = None, mensaje: str = ""):
    usuario = request.session.get("usuario")
    if not usuario:
        return RedirectResponse(url="/login", status_code=303)
    if usuario["rol"] not in ("tecnico", "admin"):
        return RedirectResponse(url="/panel", status_code=303)

    ordenes = listar_ordenes_activas() if usuario["rol"] == "admin" else listar_ordenes_tecnico(usuario["id"])
    orden_actual = obtener_orden_por_id(orden_id) if orden_id else (obtener_orden_por_id(ordenes[0]["id"]) if ordenes else None)
    fotos = ver_fotos_orden(orden_actual["id"]) if orden_actual else []
    chat = ver_chat_orden(orden_actual["id"]) if orden_actual else []

    return plantillas.TemplateResponse(
        request,
        "tecnico.html",
        {
            "usuario": usuario,
            "ordenes": ordenes,
            "orden_actual": orden_actual,
            "fotos": fotos,
            "chat": chat,
            "mensaje": mensaje,
        },
    )


@app.post("/tecnico/actualizar")
def actualizar_desde_tecnico(
    request: Request,
    orden_id: int = Form(...),
    estado: str = Form(...),
    detalle_trabajo: str = Form(""),
    recomendaciones: str = Form(""),
):
    usuario = request.session.get("usuario")
    if not usuario or usuario["rol"] not in ("tecnico", "admin"):
        return RedirectResponse(url="/login", status_code=303)

    actualizar_orden_tecnico(orden_id, estado, detalle_trabajo, recomendaciones)
    return RedirectResponse(url=f"/tecnico?orden_id={orden_id}&mensaje=Trabajo guardado.", status_code=303)


@app.post("/tecnico/foto")
async def subir_foto_tecnico(
    request: Request,
    orden_id: int = Form(...),
    archivo: UploadFile = File(...),
    descripcion: str = Form(""),
):
    usuario = request.session.get("usuario")
    if not usuario or usuario["rol"] not in ("tecnico", "admin"):
        return RedirectResponse(url="/login", status_code=303)

    os.makedirs("app/web/static/uploads", exist_ok=True)
    nombre_archivo = f"ord_{orden_id}_{int(time.time())}_{archivo.filename}"
    ruta_disco = f"app/web/static/uploads/{nombre_archivo}"
    with open(ruta_disco, "wb") as f:
        f.write(await archivo.read())

    registrar_foto_orden(orden_id, f"/static/uploads/{nombre_archivo}", descripcion or None)
    return RedirectResponse(url=f"/tecnico?orden_id={orden_id}&mensaje=Foto adjuntada.", status_code=303)


@app.post("/tecnico/chat")
def enviar_chat_tecnico(request: Request, orden_id: int = Form(...), mensaje: str = Form(...)):
    usuario = request.session.get("usuario")
    if not usuario or usuario["rol"] not in ("tecnico", "admin"):
        return RedirectResponse(url="/login", status_code=303)

    agregar_mensaje_orden(orden_id, usuario["id"], mensaje)
    return RedirectResponse(url=f"/tecnico?orden_id={orden_id}", status_code=303)


@app.get("/salir")
def cerrar_sesion(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)