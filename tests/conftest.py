import asyncio

import pytest
import pytest_asyncio
from tortoise import Tortoise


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
