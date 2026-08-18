import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.analytics import aggregate, compare_strategies
from src.api.dependencies import catalog, gateway, repository, router
from src.evaluators import evaluate
from src.models import ProviderError
from src.router import NoEligibleModelError
from src.schemas import EvaluationRequest, EvaluationResult, GenerateResponse, RouteDecision, RouteRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
app = FastAPI(title="LLM Token Economics & Intelligent Model Router", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501"], allow_methods=["GET", "POST"], allow_headers=["*"])

@app.get("/health")
def health(): return {"status": "healthy", "provider": "mock", "metrics_disclosure": "mock responses; estimated cost"}

@app.get("/models")
def models(): return {"models": [m.model_dump(mode="json") for m in catalog().models]}

@app.post("/route", response_model=RouteDecision)
def route(request: RouteRequest):
    try: return router().route(request)
    except NoEligibleModelError as exc: raise HTTPException(422, str(exc)) from exc

@app.post("/generate", response_model=GenerateResponse)
async def generate(request: RouteRequest):
    try: return await gateway().generate(request)
    except NoEligibleModelError as exc: raise HTTPException(422, str(exc)) from exc
    except ProviderError as exc: raise HTTPException(503, str(exc)) from exc

@app.post("/evaluate", response_model=EvaluationResult)
def run_evaluation(request: EvaluationRequest):
    try: return evaluate(request.prediction, request.reference, request.method)
    except ValueError as exc: raise HTTPException(422, str(exc)) from exc

@app.get("/metrics")
def metrics(): return aggregate(repository().rows())

@app.get("/routing-stats")
def routing_stats(): return compare_strategies(repository().rows())
