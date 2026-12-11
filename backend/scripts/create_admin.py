
from getpass import getpass

from pydantic import ValidationError

from app.database.connection import SessionLocal
from app.services.admin_service import create_admin


def main():
    print("Create Administrator Account")

    name = input("Name: ").strip()
    email = input("Email: ").strip()

    password = getpass("Password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return 1

    with SessionLocal() as db:
        try:
            admin = create_admin(
                db=db,
                name=name,
                email=email,
                password=password
            )

            print("Administrator created successfully.")
            print(f"Admin ID: {admin.id}")
            print(f"Email: {admin.email}")

            return 0

        except ValidationError:
            print("Invalid name, email or password.")
            return 1

        except ValueError as exc:
            print(str(exc))
            return 1


if __name__ == "__main__":
    raise SystemExit(main())
