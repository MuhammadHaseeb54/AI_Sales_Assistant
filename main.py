from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import pandas as pd
import io

from database import SessionLocal, init_db
from models import Lead, BusinessKnowledge, Rule, Message, SourceFile
from rules_engine import SalesRuleEngine
from ai_generator import AIGenerator

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.on_event("startup")
def startup(): init_db()

@app.get("/analytics/summary")
def analytics(db: Session = Depends(get_db)):
    total = db.query(Lead).count()
    hot = db.query(Lead).filter(Lead.status == "Hot").count()
    return {"total_leads": total, "hot_leads": hot, "readiness": f"{round((hot/total)*100 if total > 0 else 0)}%"}

@app.get("/source-files/")
def get_files(db: Session = Depends(get_db)):
    return db.query(SourceFile).all()

@app.delete("/source-files/{file_id}")
def delete_file(file_id: int, db: Session = Depends(get_db)):
    f = db.query(SourceFile).filter(SourceFile.id == file_id).first()
    if f: 
        db.delete(f)
        db.commit()
    return {"status": "ok"}

@app.post("/leads/upload-csv/")
async def upload(file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    df = pd.read_csv(io.BytesIO(contents))
    
    sf = SourceFile(filename=file.filename, lead_count=len(df))
    db.add(sf)
    db.commit()
    db.refresh(sf)

    engine = SalesRuleEngine(db)
    for _, r in df.iterrows():
        l = Lead(source_id=sf.id, name=r['name'], email=r['email'], job_title=r['job_title'], company_size=r['company_size'])
        db.add(l)
        db.commit()
        db.refresh(l)
        engine.evaluate_lead(l.id)
    return {"message": "Success"}

@app.get("/leads/")
def get_leads(source_id: int = None, db: Session = Depends(get_db)):
    q = db.query(Lead)
    if source_id: q = q.filter(Lead.source_id == source_id)
    return q.order_by(Lead.score.desc()).all()

@app.get("/leads/{lead_id}/explain")
def explain(lead_id: int, db: Session = Depends(get_db)):
    e = SalesRuleEngine(db)
    res = e.evaluate_lead(lead_id)
    return {"score": res["lead"].score, "reasons": res["reasoning"]}

@app.post("/leads/{lead_id}/generate-ai-message/")
async def gen_ai(lead_id: int, db: Session = Depends(get_db)):
    gen = AIGenerator(db)
    txt = gen.generate_sales_message(lead_id)
    db.add(Message(lead_id=lead_id, sender="AI", content=txt))
    db.commit()
    return {"message": txt}

@app.get("/leads/{lead_id}/history")
def history(lead_id: int, db: Session = Depends(get_db)):
    return db.query(Message).filter(Message.lead_id == lead_id).all()

@app.post("/admin/setup-business/")
async def setup(niche: str, services: str, pricing: str, db: Session = Depends(get_db)):
    db.query(BusinessKnowledge).delete()
    db.add(BusinessKnowledge(niche=niche, services=services, pricing_plans=pricing))
    db.commit()
    return {"status": "ok"}

@app.post("/admin/add-rule/")
async def add_r(field: str, value: str, points: int, reason: str, db: Session = Depends(get_db)):
    db.add(Rule(condition_field=field, condition_value=value, score_change=points, explanation=reason))
    db.commit()
    return {"status": "ok"}