from openai import OpenAI
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from models import BusinessKnowledge, Lead

load_dotenv()

class AIGenerator:
    def __init__(self, db: Session):
        self.db = db
        self.client = OpenAI(
            api_key=os.environ.get("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )

    def generate_sales_message(self, lead_id: int):
        lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
        bk = self.db.query(BusinessKnowledge).first()
        
        if not lead or not bk: return "Error: Knowledge base empty."

        prompt = f"Role: Sales for {bk.niche}. Context: {bk.services}. Pricing: {bk.pricing_plans}. Lead: {lead.name}, {lead.job_title}. Write a 1-sentence professional email."

        try:
            resp = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}]
            )
            return resp.choices[0].message.content
        except Exception as e:
            return f"API Error: {str(e)}"