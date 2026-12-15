"""Aplicación FastAPI. La app móvil se comunica solo con esta API.

Para encenderla (desde la carpeta backend):
    uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000

--host 0.0.0.0 permite que el celular, en la misma red Wi-Fi, se conecte.
Documentación de las rutas: http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.errores import registrar_errores
from app.api.rutas import arboles, auth, catalogo, jornadas

app = FastAPI(title="API Siembra de Árboles")

# Permite probar la app de Expo desde el navegador (modo web).
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

registrar_errores(app)

app.include_router(auth.router)
app.include_router(catalogo.router)
app.include_router(arboles.router)
app.include_router(jornadas.router)
