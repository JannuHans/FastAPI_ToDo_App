from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.models.todo import Todo
from app.models.user import User

from app.schemas.todo import (
    TodoCreate,
    TodoResponse
)

from app.dependencies.auth import (
    get_current_user
)
from app.models.shared_todo import SharedTodo

router = APIRouter(
    prefix="/todos",
    tags=["Todos"]
)


# CREATE TODO
@router.post(
    "",
    response_model=TodoResponse
)
async def create_todo(
    todo: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Admin cannot create todos
    if current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admins cannot create todos"
        )

    new_todo = Todo(
        title=todo.title,
        description=todo.description,
        owner_id=current_user.id
    )

    db.add(new_todo)

    db.commit()

    db.refresh(new_todo)

    return new_todo


# GET ALL TODOS OF CURRENT USER
@router.get(
    "",
    response_model=list[TodoResponse]
)
async def get_todos(
    page: int = Query(1, ge=1),
    limit: int = Query(5, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    skip = (page - 1) * limit

    todos = db.query(Todo).filter(
        Todo.owner_id == current_user.id
    ).offset(skip).limit(limit).all()

    return todos

# SEARCH TODOS
@router.get("/search")
async def search_todos(
    keyword: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    todos = db.query(Todo).filter(
        Todo.owner_id == current_user.id,
        Todo.title.ilike(f"%{keyword}%")
    ).all()

    return todos

# GET SINGLE TODO
@router.get(
    "/{todo_id}",
    response_model=TodoResponse
)
async def get_single_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    todo = db.query(Todo).filter(
        Todo.id == todo_id
    ).first()

    if not todo:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    # Ownership validation
    if todo.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Not authorized"
        )

    return todo


# DELETE TODO
@router.delete("/{todo_id}")
async def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    todo = db.query(Todo).filter(
        Todo.id == todo_id
    ).first()

    if not todo:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    # Owner OR admin can delete
    if (
        todo.owner_id != current_user.id
        and not current_user.is_admin
    ):
        raise HTTPException(
            status_code=403,
            detail="Not authorized"
        )

    db.delete(todo)

    db.commit()

    return {
        "message": "Todo deleted successfully"
    }

# SHARE TODO
@router.post("/{todo_id}/share")
async def share_todo(
    todo_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Find todo
    todo = db.query(Todo).filter(
        Todo.id == todo_id
    ).first()

    if not todo:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    # Only owner can share
    if todo.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to share"
        )

    # Check target user
    target_user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not target_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Prevent duplicate sharing
    existing_share = db.query(SharedTodo).filter(
        SharedTodo.todo_id == todo_id,
        SharedTodo.user_id == user_id
    ).first()

    if existing_share:
        raise HTTPException(
            status_code=400,
            detail="Todo already shared"
        )

    # Create sharing entry
    shared_todo = SharedTodo(
        todo_id=todo_id,
        user_id=user_id
    )

    # Update shared flag
    todo.shared = True

    db.add(shared_todo)

    db.commit()

    return {
        "message": "Todo shared successfully"
    }

# GET SHARED TODOS
@router.get("/shared/list")
async def get_shared_todos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    shared_entries = db.query(SharedTodo).filter(
        SharedTodo.user_id == current_user.id
    ).all()

    todo_ids = [
        entry.todo_id
        for entry in shared_entries
    ]

    todos = db.query(Todo).filter(
        Todo.id.in_(todo_ids)
    ).all()

    return todos