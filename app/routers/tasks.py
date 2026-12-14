from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import auth, models, schemas
from app.database import get_db

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_user_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
) -> models.Task:
    task = db.scalar(select(models.Task).where(models.Task.id == task_id))
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return task


@router.get("/", response_model=list[schemas.TaskOut])
def get_tasks(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
) -> list[models.Task]:
    return list(
        db.scalars(
            select(models.Task).where(models.Task.user_id == current_user.id)
        )
    )


@router.post(
    "/",
    response_model=schemas.TaskOut,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
) -> models.Task:
    db_task = models.Task(
        title=task.title,
        description=task.description,
        is_completed=task.is_completed,
        priority=task.priority,
        due_date=task.due_date,
        user_id=current_user.id,
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(task: models.Task = Depends(get_user_task)) -> models.Task:
    return task


@router.patch("/{task_id}", response_model=schemas.TaskOut)
def update_task(
    task_update: schemas.TaskUpdate,
    task: models.Task = Depends(get_user_task),
    db: Session = Depends(get_db),
) -> models.Task:
    for key, value in task_update.model_dump(exclude_unset=True).items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_task(
    task: models.Task = Depends(get_user_task),
    db: Session = Depends(get_db),
) -> Response:
    db.delete(task)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{task_id}/toggle", response_model=schemas.TaskOut)
def toggle_task(
    task: models.Task = Depends(get_user_task),
    db: Session = Depends(get_db),
) -> models.Task:
    task.is_completed = not task.is_completed
    db.commit()
    db.refresh(task)
    return task