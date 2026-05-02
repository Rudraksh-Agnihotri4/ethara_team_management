from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    @staticmethod
    def count_users(db: Session) -> int:
        return db.query(User).count()

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        return db.query(User).filter(User.email == email.lower()).first()

    @staticmethod
    def list_users(db: Session) -> list[User]:
        return db.query(User).order_by(User.name.asc()).all()

    @staticmethod
    def create_user(db: Session, name: str, email: str, hashed_password: str, role: str) -> User:
        user = User(
            name=name.strip(),
            email=email.lower(),
            hashed_password=hashed_password,
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

