from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.schemas import ApproveStepRequest, CreateTaskRequest, TaskStatus
from app.services.workflow.engine import workflow_engine

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("", response_model=TaskStatus)
async def create_task(req: CreateTaskRequest) -> TaskStatus:
    return workflow_engine.create_task(req)


@router.get("/{task_id}", response_model=TaskStatus)
async def get_task(task_id: str) -> TaskStatus:
    try:
        return workflow_engine.get_status(task_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="任务不存在")


@router.post("/{task_id}/upload", response_model=TaskStatus)
async def upload_material(
    task_id: str,
    file: UploadFile = File(...),
) -> TaskStatus:
    try:
        return await workflow_engine.upload_material(task_id, file.filename or "upload.png")
    except KeyError:
        raise HTTPException(status_code=404, detail="任务不存在")


@router.post("/{task_id}/approve", response_model=TaskStatus)
async def approve_step(task_id: str, req: ApproveStepRequest) -> TaskStatus:
    try:
        return await workflow_engine.approve_step(task_id, req)
    except KeyError:
        raise HTTPException(status_code=404, detail="任务不存在")
