from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.monitor import get_system_metrics

app = FastAPI(
    title="System Monitoring Dashboard",
    description="Real-time CPU, RAM, disk, and GPU monitoring dashboard.",
    version="0.1.0",
)

templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "dashboard.html")


@app.get("/api/metrics")
def metrics() -> dict:
    return get_system_metrics()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
