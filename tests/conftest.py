import asyncio

import pytest
import pytest_asyncio
from fastapi import FastAPI
from httpx import AsyncClient
from httpx._transports.asgi import ASGITransport
from tortoise import Tortoise

from app.views import router as auth_router


@pytest.fixture(scope="session")
def event_loop():
	loop = asyncio.new_event_loop()
	yield loop
	loop.close()


@pytest_asyncio.fixture()
async def db():
	await Tortoise.init(
		db_url="sqlite://:memory:",
		modules={"models": ["app.models"]},
	)
	await Tortoise.generate_schemas()
	yield
	await Tortoise.close_connections()


@pytest_asyncio.fixture()
async def client(db):
	app = FastAPI()
	app.include_router(auth_router)
	async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as async_client:
		yield async_client
