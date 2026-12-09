from __future__ import annotations

import secrets
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import Settings, get_settings
from .database import Database
from .models import LEAD_STATUSES
from .repository import LeadRepository
from .schemas import LeadCreate, LeadRead, LeadStatusUpdate


BASE_DIR = Path(__file__).resolve().parent
security = HTTPBasic()


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    database = Database(settings.database_path)
    database.initialize()
    repository = LeadRepository(database)

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Telegram lead collection with a lightweight CRM dashboard.",
    )
    app.state.settings = settings
    app.state.repository = repository
    app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
    templates = Jinja2Templates(directory=BASE_DIR / "templates")

    def require_admin(
        credentials: HTTPBasicCredentials = Depends(security),
    ) -> str:
        username_ok = secrets.compare_digest(
            credentials.username.encode(), settings.admin_username.encode()
        )
        password_ok = secrets.compare_digest(
            credentials.password.encode(), settings.admin_password.encode()
        )
        if not (username_ok and password_ok):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Basic"},
            )
        return credentials.username

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": settings.app_name}

    @app.get("/", response_class=HTMLResponse)
    def landing(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="landing.html",
            context={"app_name": settings.app_name},
        )

    @app.post("/request")
    def create_public_request(
        name: str = Form(...),
        phone: str = Form(...),
        service_name: str = Form(...),
        comment: str = Form(""),
    ):
        repository.create(
            LeadCreate(
                name=name,
                phone=phone,
                service=service_name,
                comment=comment,
                source="website",
            )
        )
        return RedirectResponse(url="/?sent=1", status_code=303)

    @app.get("/admin", response_class=HTMLResponse)
    def admin_dashboard(
        request: Request,
        lead_status: str | None = None,
        _: str = Depends(require_admin),
    ):
        if lead_status and lead_status not in LEAD_STATUSES:
            raise HTTPException(status_code=400, detail="Unknown status")
        return templates.TemplateResponse(
            request=request,
            name="admin.html",
            context={
                "leads": repository.list(lead_status),
                "statistics": repository.statistics(),
                "statuses": LEAD_STATUSES,
                "selected_status": lead_status,
            },
        )

    @app.post("/admin/leads/{lead_id}/status")
    def admin_update_status(
        lead_id: int,
        lead_status: str = Form(...),
        _: str = Depends(require_admin),
    ):
        update = LeadStatusUpdate(status=lead_status)
        lead = repository.update_status(lead_id, update.status)
        if lead is None:
            raise HTTPException(status_code=404, detail="Lead not found")
        return RedirectResponse(url="/admin", status_code=303)

    @app.post("/api/leads", response_model=LeadRead, status_code=201)
    def api_create_lead(data: LeadCreate) -> LeadRead:
        return LeadRead.model_validate(repository.create(data))

    @app.get("/api/leads", response_model=list[LeadRead])
    def api_list_leads(
        lead_status: str | None = None,
        _: str = Depends(require_admin),
    ) -> list[LeadRead]:
        if lead_status and lead_status not in LEAD_STATUSES:
            raise HTTPException(status_code=400, detail="Unknown status")
        return [LeadRead.model_validate(item) for item in repository.list(lead_status)]

    @app.patch("/api/leads/{lead_id}", response_model=LeadRead)
    def api_update_lead(
        lead_id: int,
        data: LeadStatusUpdate,
        _: str = Depends(require_admin),
    ) -> LeadRead:
        lead = repository.update_status(lead_id, data.status)
        if lead is None:
            raise HTTPException(status_code=404, detail="Lead not found")
        return LeadRead.model_validate(lead)

    return app


app = create_app()

