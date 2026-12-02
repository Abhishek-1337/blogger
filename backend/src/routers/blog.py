from celery.result import AsyncResult
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from src.auth import get_current_user
from src.db import (
    find_existing_entry,
    find_or_link_entry_by_query,
    get_latest_regenerated_content,
    get_search_entry,
    list_search_entries,
)
from src.models import User
from src.rate_limit import limit_generation, limit_polling, limit_reads
from src.services.celery_app import celery_app
from src.types import (
    RegenerateBlogRequest,
    BlogRequest,
    BlogResponse,
    EnqueueResponse,
    SearchSummaryOut,
    TaskStatusResponse,
)
from src.worker import generate_blog as generate_blog_task
from src.worker import regenerate_blog as regenerate_blog_task

from .shared import db_errors, to_blog_response, to_regenerated_response

router = APIRouter()


@router.get("/searches", response_model=list[SearchSummaryOut], dependencies=[Depends(limit_reads)])
@db_errors
async def list_searches(limit: int = 50, user: User = Depends(get_current_user)):
    entries = await list_search_entries(min(max(limit, 1), 200), user.id)
    return [
        SearchSummaryOut(
            id=e.id,
            query=e.query,
            created_at=e.created_at,
            outline_approved=e.content.outline_approved,
        )
        for e in entries
    ]


@router.get("/searches/{entry_id}", response_model=BlogResponse, dependencies=[Depends(limit_reads)])
@db_errors
async def get_search(entry_id: int, user: User = Depends(get_current_user)):
    entry = await get_search_entry(entry_id, user.id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Search not found.")
    return to_blog_response(entry)


@router.get(
    "/searches/{entry_id}/regenerated",
    response_model=BlogResponse,
    dependencies=[Depends(limit_reads)],
)
@db_errors
async def get_regenerated_search(entry_id: int, user: User = Depends(get_current_user)):
    entry = await get_search_entry(entry_id, user.id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Search not found.")
    regenerated = await get_latest_regenerated_content(entry.id)
    if regenerated is None:
        raise HTTPException(status_code=404, detail="Regenerated blog not found.")
    return to_regenerated_response(entry, regenerated)


@router.put(
    "/blog/regenerate",
    response_model=EnqueueResponse,
    status_code=202,
    dependencies=[Depends(limit_generation)],
)
@db_errors
async def regenerate_blog(req: RegenerateBlogRequest, user: User = Depends(get_current_user)):
    blog_id = req.blog_id.strip()
    if not blog_id:
        raise HTTPException(
            status_code=422,
            detail="Blog ID should be attached for the blog to be regenerated.",
        )
    try:
        entry_id = int(blog_id)
    except ValueError:
        raise HTTPException(status_code=422, detail="Blog ID must be a valid entry ID.")

    entry = await find_existing_entry(entry_id, user.id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Blog not found.")

    try:
        task = regenerate_blog_task.delay(entry.query, entry.id, user.id)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Queue unavailable: {e}")
    return EnqueueResponse(task_id=task.id, status="queued", entry_id=entry.id)



@router.post("/blog/enqueue", response_model=EnqueueResponse, status_code=202, dependencies=[Depends(limit_generation)])
@db_errors
async def enqueue_blog(req: BlogRequest, user: User = Depends(get_current_user)):
    query = req.query.strip()
    
    if not query:
        raise HTTPException(status_code=422, detail="Query must not be empty.")
    existing_id = await find_or_link_entry_by_query(query, user.id)
    if existing_id is not None:
        return JSONResponse(
            status_code=200,
            content={"task_id": "", "status": "duplicate", "entry_id": existing_id},
        )

    try:
        task = generate_blog_task.delay(query, user.id)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Queue unavailable: {e}")
    return EnqueueResponse(task_id=task.id, status="queued")


@router.get("/blog/tasks/{task_id}", response_model=TaskStatusResponse, dependencies=[Depends(limit_polling)])
@db_errors
async def get_blog_task(task_id: str, user: User = Depends(get_current_user)):
    try:
        result = AsyncResult(task_id, app=celery_app)
        state = result.state
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Queue unavailable: {e}")
    if state == "SUCCESS":
        payload = result.result or {}
        return TaskStatusResponse(
            task_id=task_id,
            status="SUCCESS",
            entry_id=payload.get("entry_id"),
            regenerated_id=payload.get("regenerated_id"),
            outline_approved=payload.get("outline_approved"),
            total_tokens=payload.get("total_tokens"),
            est_cost_usd=payload.get("est_cost_usd"),
        )
    if state == "FAILURE":
        return TaskStatusResponse(
            task_id=task_id, status="FAILURE", error=str(result.result)
        )
    message = None
    stage = None
    if isinstance(result.info, dict):
        message = result.info.get("message")
        stage = result.info.get("stage")
    return TaskStatusResponse(
        task_id=task_id, status=state, stage=stage, message=message
    )
