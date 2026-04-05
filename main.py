from fastapi import FastAPI
from routes import web, auth
from starlette.middleware.sessions import SessionMiddleware

#from .database import engine, Base
from packages.database import engine, Base
from packages.config import settings

Base.metadata.create_all(bind=engine)



app = FastAPI()
app.include_router(web.router)
app.include_router(auth.router)
app.add_middleware(SessionMiddleware, secret_key = settings.SECRET_KEY)

@app.get("/")
async def root():
    return "Hola desde /"