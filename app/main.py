from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

from app.config import TORTOISE_ORM
from app.models import User


app = FastAPI(title="TortoiseORM Hello World")

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=False,  # Always False in prod — aerich owns the schema
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {"message": "Hello from TortoiseORM!"}


@app.get("/users")
async def list_users():
    return await User.all().values("id", "name", "email", "bio", "created_at")


@app.post("/users", status_code=201)
async def create_user(name: str, email: str):
    user = await User.create(name=name, email=email)
    return {"id": user.id, "name": user.name, "email": user.email}
