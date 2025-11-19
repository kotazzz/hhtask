import argparse
import asyncio
import sys
from getpass import getpass

from app.db import init_db, close_db
from app.models import User
from app.service import ensure_super_admin_user


DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_EMAIL = "admin@example.com"


async def _create_super_admin(username: str, password: str, email: str | None) -> None:
	existing = await ensure_super_admin_user(username=username, password=password, email=email)
	print(f"Super admin '{existing.username}' is ready")


def build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(description="Admin management commands")
	subparsers = parser.add_subparsers(dest="command")

	create_parser = subparsers.add_parser(
		"create-admin",
		help="Создать/обновить супер-админа c дефолтными логином и почтой (спросит пароль)",
	)
	create_parser.set_defaults(command="create-admin")

	compat_parser = subparsers.add_parser(
		"ensure-super-admin",
		help="Create or update the SuperAdmin user (non-interactive)",
	)
	compat_parser.add_argument("--username", required=True)
	compat_parser.add_argument("--password", required=True)
	compat_parser.add_argument("--email", required=False)
	compat_parser.set_defaults(command="ensure-super-admin")

	return parser


def main() -> None:
	parser = build_parser()
	args = parser.parse_args()

	if not getattr(args, "command", None):
		parser.print_help()
		sys.exit(1)

	async def runner() -> None:
		await init_db()
		try:
			if args.command == "ensure-super-admin":
				await _create_super_admin(args.username, args.password, args.email)
				return

			# Interactive create-admin flow
			username = DEFAULT_ADMIN_USERNAME
			email = DEFAULT_ADMIN_EMAIL
			# Check if user already exists
			existing = await User.get_or_none(username=username)
			if existing:
				answer = input(
					f"Пользователь '{username}' уже существует. Поменять пароль? [y/N]: "
				).strip().lower()
				if answer not in ("y", "yes"):  # do nothing
					print("Операция отменена, пароль не изменён.")
					return
			password = getpass("Введите новый пароль для admin: ") if existing else getpass("Введите пароль для admin: ")
			if not password:
				raise SystemExit("Пароль не может быть пустым")
			await _create_super_admin(username=username, password=password, email=email)
		except ValueError as exc:
			raise SystemExit(str(exc))
		finally:
			await close_db()

	asyncio.run(runner())


if __name__ == "__main__":
	main()
