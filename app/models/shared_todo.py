from sqlalchemy import (
    Column,
    Integer,
    ForeignKey
)

from app.database import Base


class SharedTodo(Base):

    __tablename__ = "shared_todos"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    todo_id = Column(
        Integer,
        ForeignKey("todos.id")
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )