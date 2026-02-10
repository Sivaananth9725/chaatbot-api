# from sqlalchemy.orm import Session
# from models import User
# from schemas import UserCreate, UserLogin

# def signup_user(db: Session, user: UserCreate):
#     existing = db.query(User).filter(User.email == user.email).first()
#     if existing:
#         return None

#     new_user = User(
#         name=user.name,
#         email=user.email,
#         password=user.password
#     )
#     db.add(new_user)
#     db.commit()
#     db.refresh(new_user)
#     return new_user

# def login_user(db: Session, data: UserLogin):
#     user = db.query(User).filter(
#         User.email == data.email,
#         User.password == data.password
#     ).first()
#     return user
