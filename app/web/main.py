from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.usuarios.servicios import iniciar_sesion

app = FastAPI(title="Portal E&E Automotriz")

# Esta línea crea la "manilla" cifrada para recordar quién inició sesión en el navegador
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
    # Guardamos los datos del usuario en la sesión del navegador
    request.session["usuario"] = usuario
    return RedirectResponse(url="/panel", status_code=303)


@app.get("/panel", response_class=HTMLResponse)
def mostrar_panel(request: Request):
    usuario = request.session.get("usuario")
    if not usuario:
        return RedirectResponse(url="/login", status_code=303)
    return plantillas.TemplateResponse(request, "panel.html", {"usuario": usuario})


@app.get("/salir")
def cerrar_sesion(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)