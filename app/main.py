from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .generator import generate_task
from .models import CheckSolutionRequest, CheckSolutionResponse, GenerateTaskRequest, TaskPayload
from .runner import run_solution_checks

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="АС-ГП-Python MVP")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

TASKS_STORE: dict[str, TaskPayload] = {}


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/generate-task", response_model=TaskPayload)
def api_generate_task(req: GenerateTaskRequest) -> TaskPayload:
    task = generate_task(req)
    TASKS_STORE[task.task_id] = task
    return task


@app.post("/api/check-solution", response_model=CheckSolutionResponse)
def api_check_solution(req: CheckSolutionRequest) -> CheckSolutionResponse:
    task = TASKS_STORE.get(req.task_id)
    if not task:
        # Если сервер перезапускался, восстановим дефолтную задачу по task_id
        parts = req.task_id.split("-", 1)
        topic = "dicts_exceptions" if parts[0] == "dicts" else "lists_functions"
        idx = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
        task = generate_task(GenerateTaskRequest(topic=topic, variant_index=idx))
        TASKS_STORE[task.task_id] = task

    if not req.code.strip():
        raise HTTPException(status_code=400, detail="Код решения не может быть пустым")

    return run_solution_checks(task, req.code)