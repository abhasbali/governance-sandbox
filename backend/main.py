# main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.db import Base, engine, SessionLocal
from backend.models import Experiment, Run, Event, Metric
from backend.simulation.runner import run_experiment
from backend.simulation.classifier import classify_ai

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Governance Sandbox MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExperimentIn(BaseModel):
    name: str
    config: dict

class ClassifyIn(BaseModel):
    name: str
    description: str

@app.post("/api/experiments")
def create_experiment(payload: ExperimentIn):
    db = SessionLocal()
    exp = Experiment(name=payload.name, config=payload.config)
    db.add(exp); db.commit(); db.refresh(exp); db.close()
    return {"id": exp.id, "name": exp.name, "config": exp.config}

@app.post("/api/experiments/{exp_id}/run")
def start_run(exp_id: int):
    db = SessionLocal()
    exp = db.query(Experiment).filter(Experiment.id == exp_id).first()
    if not exp:
        db.close(); raise HTTPException(status_code=404, detail="Experiment not found")
    run = Run(experiment_id=exp.id, status="running")
    db.add(run); db.commit(); db.refresh(run)
    def log_fn(event): db.add(Event(run_id=run.id, actor="sim", action=event.get("type"), outcome=event)); db.commit()
    metrics = run_experiment(exp.config, log_fn=log_fn)
    for name, val in metrics.items(): db.add(Metric(run_id=run.id, name=name, value=float(val)))
    run.status = "finished"; db.commit(); db.refresh(run); db.close()
    return {"run_id": run.id, "metrics": metrics}

@app.get("/api/experiments/{exp_id}/logs")
def get_logs(exp_id: int):
    db = SessionLocal()
    exp = db.query(Experiment).filter(Experiment.id == exp_id).first()
    if not exp:
        db.close(); raise HTTPException(status_code=404, detail="Experiment not found")
    run = db.query(Run).filter(Run.experiment_id == exp.id).order_by(Run.id.desc()).first()
    if not run:
        db.close(); return {"events": []}
    events = db.query(Event).filter(Event.run_id == run.id).order_by(Event.id.asc()).all()
    out = [{"id": ev.id, "ts": ev.ts.isoformat(), "actor": ev.actor, "action": ev.action, "outcome": ev.outcome} for ev in events]
    db.close(); return {"run_id": run.id, "events": out}

@app.post("/api/classify")
def classify_ai_system(payload: ClassifyIn):
    """Classify an AI system according to EU AI Act risk categories"""
    try:
        result = classify_ai(payload.name, payload.description)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")
