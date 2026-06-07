from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Boolean

class Base(DeclarativeBase):
    pass

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[String] = mapped_column(String(100), nullable=False)
    description: Mapped[String| None] = mapped_column(String(1000))
    done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)