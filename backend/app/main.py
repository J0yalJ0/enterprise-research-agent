from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.company import router as company_router
from app.api.report import router as report_router

app = FastAPI(title="Enterprise Research Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(company_router)
app.include_router(report_router)
