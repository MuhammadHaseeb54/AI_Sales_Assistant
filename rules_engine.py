from sqlalchemy.orm import Session
from models import Lead, Rule

class SalesRuleEngine:
    def __init__(self, db: Session):
        self.db = db

    def evaluate_lead(self, lead_id: int):
        lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead: return None

        rules = self.db.query(Rule).all()
        total_score = 0
        reasons = []

        for rule in rules:
            val = getattr(lead, rule.condition_field, "")
            if str(val).lower() == str(rule.condition_value).lower():
                total_score += rule.score_change
                reasons.append(rule.explanation)

        lead.score = total_score
        if total_score >= 70: lead.status = "Hot"
        elif total_score >= 40: lead.status = "Warm"
        else: lead.status = "Cold"
        
        self.db.commit()
        return {"lead": lead, "reasoning": reasons}