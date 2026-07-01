from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.db.session import init_db
from app.routes import (
    approvals,
    audit,
    connectors,
    demo,
    evals,
    health,
    policies,
    replay,
    tasks,
    tools,
)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.version,
        description="Tool governance runtime for AI Agents.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def on_startup() -> None:
        init_db()

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        message = str(exc.detail)
        code = message.upper().replace(" ", "_").replace(".", "")
        if exc.status_code == 404 and "approval" in message.lower():
            code = "APPROVAL_NOT_FOUND"
        elif exc.status_code == 404 and "task" in message.lower():
            code = "TASK_NOT_FOUND"
        elif exc.status_code == 404 and "eval" in message.lower():
            code = "EVAL_NOT_FOUND"
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": code,
                    "message": message,
                    "details": {"path": str(request.url.path)},
                }
            },
        )

    app.include_router(health.router, prefix="/api", tags=["health"])
    app.include_router(connectors.router, prefix="/api/connectors", tags=["connectors"])
    app.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])
    app.include_router(tools.router, prefix="/api/tools", tags=["tools"])
    app.include_router(policies.router, prefix="/api/policies", tags=["policies"])
    app.include_router(approvals.router, prefix="/api/approvals", tags=["approvals"])
    app.include_router(audit.router, prefix="/api", tags=["audit"])
    app.include_router(replay.router, prefix="/api", tags=["replay"])
    app.include_router(evals.router, prefix="/api/evals", tags=["evals"])
    app.include_router(demo.router, prefix="/api/demo", tags=["demo"])
    return app


app = create_app()
