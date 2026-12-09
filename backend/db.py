"""数据库连接与模型（独立演示用 SQLite；合并进 A 的项目时只保留 Product 类）。"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "admin_demo.db")
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    category_id: Mapped[int]
    name: Mapped[str]
    subtitle: Mapped[str | None] = mapped_column(default=None)
    # 金额单位：分（整数）——契约规定，前端 api 层 ÷100 显示
    price: Mapped[int]
    stock: Mapped[int] = mapped_column(default=0)
    sales: Mapped[int] = mapped_column(default=0)
    main_image: Mapped[str | None] = mapped_column(default=None)
    description: Mapped[str | None] = mapped_column(default=None)
    # 1 上架 / 0 下架
    status: Mapped[int] = mapped_column(default=1)
    created_at: Mapped[str | None] = mapped_column(default=None)


class User(Base):
    """只为演示鉴权；合并进 A 的项目后删掉，用他的 users 表。"""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    role: Mapped[str] = mapped_column(default="user")
    nickname: Mapped[str | None] = mapped_column(default=None)


def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
