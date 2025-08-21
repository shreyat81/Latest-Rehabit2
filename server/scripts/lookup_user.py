import sys
from server.app import app
from server.models import db, User


def main():
    if len(sys.argv) < 2:
        print("Usage: python server/scripts/lookup_user.py <email>")
        sys.exit(1)
    email = sys.argv[1]
    with app.app_context():
        user = User.query.filter_by(email=email).first()
        if not user:
            print("NOT_FOUND")
            sys.exit(2)
        print(user.id)


if __name__ == "__main__":
    main()
