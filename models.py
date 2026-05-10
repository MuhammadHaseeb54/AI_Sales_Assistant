from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from database import Base
import datetime

class SourceFile(Base):
    __tablename__ = "source_files"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)
    lead_count = Column(Integer, default=0)
    leads = relationship("Lead", back_populates="source", cascade="all, delete-orphan")

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("source_files.id")) 
    name = Column(String)
    email = Column(String)
    job_title = Column(String)
    company_size = Column(Integer)
    score = Column(Integer, default=0)
    status = Column(String, default="Cold")
    source = relationship("SourceFile", back_populates="leads")

class BusinessKnowledge(Base):
    __tablename__ = "business_knowledge"
    id = Column(Integer, primary_key=True, index=True)
    niche = Column(String)
    services = Column(Text)
    pricing_plans = Column(Text)
    faqs = Column(Text)

class Rule(Base):
    __tablename__ = "rules"
    id = Column(Integer, primary_key=True, index=True)
    condition_field = Column(String)
    condition_value = Column(String)
    score_change = Column(Integer)
    explanation = Column(String)

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    sender = Column(String)
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)