import asyncio

import pytest
import pytest_asyncio
from fastapi import FastAPI
from httpx import AsyncClient
from httpx._transports.asgi import ASGITransport
from tortoise import Tortoise

from app import service
from app.views import router as auth_router
from app.admin_views import (
	permissions_router,
	resources_router,
	roles_router,
	users_router,
)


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
	# Include resource_router for user-facing resource operations
	from app.views import resource_router
	app.include_router(resource_router)
	# Include admin routers
	app.include_router(resources_router)
	app.include_router(roles_router)
	app.include_router(permissions_router)
	app.include_router(users_router)
	async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as async_client:
		yield async_client


@pytest_asyncio.fixture()
async def super_admin_headers(client):
	password = "rootpass123"
	await service.ensure_super_admin_user("root", password, "root@example.com")
	login = await client.post("/auth/login", json={"username": "root", "password": password})
	assert login.status_code == 200
	token = login.json()["access_token"]
	return {"Authorization": f"Bearer {token}"}
