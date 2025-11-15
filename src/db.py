from tortoise import Tortoise
from src.config import settings


TORTOISE_ORM = {
    "connections": {
        "default": settings.DATABASE_URL
    },
    "apps": {
        "models": {
            "models": ["src.models", "aerich.models"],
            "default_connection": "default",
        }
    },
}


async def init_db():
    await Tortoise.init(config=TORTOISE_ORM)
    # TODO: Заменить на миграции aerich
    await Tortoise.generate_schemas()


async def close_db():
    await Tortoise.close_connections()
