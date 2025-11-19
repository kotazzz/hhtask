import argparse
import asyncio

from app.db import init_db, close_db
from app.service import ensure_super_admin_user


async def _create_super_admin(username: str, password: str, email: str | None) -> None:
	existing = await ensure_super_admin_user(username=username, password=password, email=email)
	print(f"Super admin '{existing.username}' is ready")


def main() -> None:
	parser = argparse.ArgumentParser(description="Create or update the SuperAdmin user")
	parser.add_argument("--username", required=True)
	parser.add_argument("--password", required=True)
	parser.add_argument("--email", required=False)
	args = parser.parse_args()

	async def runner() -> None:
		await init_db()
		try:
			await _create_super_admin(args.username, args.password, args.email)
		except ValueError as exc:
			raise SystemExit(str(exc))
		finally:
			await close_db()

	asyncio.run(runner())


if __name__ == "__main__":
	main()
