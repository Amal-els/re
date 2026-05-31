import argparse
import getpass
import sys
from pathlib import Path
from urllib.parse import urlparse

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql


ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create the local PostgreSQL database/user and initialize app tables."
    )
    parser.add_argument(
        "--admin-user",
        default="postgres",
        help="PostgreSQL admin user to connect with. Defaults to postgres.",
    )
    parser.add_argument(
        "--admin-password",
        help="PostgreSQL admin password. If omitted, you will be prompted.",
    )
    parser.add_argument(
        "--maintenance-db",
        default="postgres",
        help="Database to connect to for admin operations. Defaults to postgres.",
    )
    return parser.parse_args()


def quote_literal(value: str) -> sql.Composed:
    return sql.Literal(value)


def main() -> None:
    load_dotenv(ROOT / ".env")

    from app.core.config import settings
    from app.core.database import Base, engine
    from app.models.post import PlatformPost, Post  # noqa: F401

    args = parse_args()
    admin_password = args.admin_password or getpass.getpass(
        f"Password for PostgreSQL admin user '{args.admin_user}': "
    )

    parsed = urlparse(settings.database_url)
    app_db_name = parsed.path.lstrip("/")
    app_db_user = parsed.username
    app_db_password = parsed.password
    app_db_host = parsed.hostname or "localhost"
    app_db_port = parsed.port or 5432

    if not app_db_name or not app_db_user or app_db_password is None:
        raise ValueError("DATABASE_URL must include database name, username, and password.")

    admin_conn = psycopg2.connect(
        dbname=args.maintenance_db,
        user=args.admin_user,
        password=admin_password,
        host=app_db_host,
        port=app_db_port,
    )
    admin_conn.autocommit = True

    with admin_conn.cursor() as cursor:
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (app_db_user,))
        role_exists = cursor.fetchone() is not None

        if role_exists:
            cursor.execute(
                sql.SQL("ALTER USER {} WITH PASSWORD {}").format(
                    sql.Identifier(app_db_user),
                    quote_literal(app_db_password),
                )
            )
            print(f"Updated password for role '{app_db_user}'.")
        else:
            cursor.execute(
                sql.SQL("CREATE USER {} WITH PASSWORD {}").format(
                    sql.Identifier(app_db_user),
                    quote_literal(app_db_password),
                )
            )
            print(f"Created role '{app_db_user}'.")

        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (app_db_name,))
        db_exists = cursor.fetchone() is not None

        if not db_exists:
            cursor.execute(
                sql.SQL("CREATE DATABASE {} OWNER {}").format(
                    sql.Identifier(app_db_name),
                    sql.Identifier(app_db_user),
                )
            )
            print(f"Created database '{app_db_name}'.")
        else:
            print(f"Database '{app_db_name}' already exists.")

        cursor.execute(
            sql.SQL("GRANT ALL PRIVILEGES ON DATABASE {} TO {}").format(
                sql.Identifier(app_db_name),
                sql.Identifier(app_db_user),
            )
        )
        print(f"Granted database privileges on '{app_db_name}' to '{app_db_user}'.")

    admin_conn.close()

    Base.metadata.create_all(bind=engine)
    print("Initialized application tables.")
    print("PostgreSQL setup complete.")


if __name__ == "__main__":
    main()
