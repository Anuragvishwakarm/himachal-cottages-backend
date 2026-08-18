import argparse
import asyncio
import getpass

from sqlalchemy import func, select

from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.admin import Admin


async def create_admin(
    name: str,
    email: str,
    is_superadmin: bool,
) -> None:
    normalized_email = email.lower().strip()

    password = getpass.getpass(
        "Enter admin password: "
    )

    confirm_password = getpass.getpass(
        "Confirm admin password: "
    )

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters"
        )

    if password != confirm_password:
        raise ValueError(
            "Passwords do not match"
        )

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Admin).where(
                func.lower(Admin.email) == normalized_email
            )
        )

        existing_admin = result.scalar_one_or_none()

        if existing_admin:
            raise ValueError(
                "An admin with this email already exists"
            )

        admin = Admin(
            name=name.strip(),
            email=normalized_email,
            hashed_password=hash_password(password),
            role=(
                "SUPERADMIN"
                if is_superadmin
                else "ADMIN"
            ),
            is_active=True,
            is_superadmin=is_superadmin,
        )

        db.add(admin)
        await db.commit()
        await db.refresh(admin)

        print("")
        print("Admin created successfully")
        print(f"ID: {admin.id}")
        print(f"Name: {admin.name}")
        print(f"Email: {admin.email}")
        print(f"Role: {admin.role}")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create an admin account"
    )

    parser.add_argument(
        "--name",
        required=True,
        help="Admin full name",
    )

    parser.add_argument(
        "--email",
        required=True,
        help="Admin email address",
    )

    parser.add_argument(
        "--superadmin",
        action="store_true",
        help="Create a superadmin account",
    )

    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_arguments()

    asyncio.run(
        create_admin(
            name=arguments.name,
            email=arguments.email,
            is_superadmin=arguments.superadmin,
        )
    )