"""Web page and HTTP API.

    GET  /            paste-a-draft page
    POST /v1/check    {"text": "...", "mode": "lite"|"full"}  ->  verdicts as JSON
    GET  /v1/health   index coverage
"""
from importlib import resources
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from . import __version__
from .checker import check_text, summary
from .config import index_path
from .index import Index

MAX_CHARS = 200_000


class CheckRequest(BaseModel):
    text: str = Field(..., description="The draft or AI answer to check")
    mode: str | None = Field(None, description="off, lite or full")


def create_app(db_path: Path | None = None) -> FastAPI:
    app = FastAPI(title="High Court Citation Checker", version=__version__)
    # The browser extension calls the API from chat websites, so allow cross-origin requests.
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"],
                       allow_headers=["*"])
    index = Index(db_path or index_path())

    @app.get("/", response_class=HTMLResponse)
    def page():
        return resources.files("hccheck").joinpath("static/index.html").read_text(encoding="utf-8")

    @app.get("/v1/health")
    def health():
        return {"status": "ok", "version": __version__, "courts": index.court_name(),
                "decision_years": [index.min_year, index.max_year]}

    @app.post("/v1/check")
    def check(req: CheckRequest):
        if len(req.text) > MAX_CHARS:
            raise HTTPException(413, f"Text is too long (limit {MAX_CHARS:,} characters).")
        if req.mode and req.mode not in ("off", "lite", "full"):
            raise HTTPException(422, "mode must be off, lite or full")
        results = check_text(req.text, index, req.mode)
        return {"summary": summary(results), "results": [r.to_dict() for r in results],
                "coverage": {"courts": index.court_name(), "decision_years": [index.min_year, index.max_year]}}

    return app
