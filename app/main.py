from fastapi import FastAPI
from app.database import Base, engine

from app.models import user, todo, shared_todo

from app.routes.auth import router as auth_router
from app.routes.todos import router as todo_router
from app.routes.user import router as user_router

from app.middleware.logging import log_requests

from app.exceptions.handlers import (
    global_exception_handler
)

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.middleware("http")(log_requests)

app.add_exception_handler(
    Exception,
    global_exception_handler
)
# Include routers
app.include_router(auth_router)
app.include_router(todo_router)
app.include_router(user_router)

@app.get("/")
async def root():
    return {
        "message": "FastAPI Todo App"
    }