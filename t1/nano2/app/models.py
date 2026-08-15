from sqlalchemy import Column, Integer, String, Date
from .database import Base

class Studio(Base):
   __tablename__ = "studios"

   id = Column(Integer, primary_key=True, index=True)
   name = Column(String, unique=True, index=True)
   established = Column(Date, nullable=True)