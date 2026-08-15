from sqlalchemy import Column, Integer, String, Date, Text
from .database import Base

class Anime(Base):
   __tablename__ = "animes"

   id = Column(Integer, primary_key=True, index=True)
   title = Column(String, index=True)
   episodes = Column(Integer, nullable=True)
   averageScore = Column(Integer, nullable=True)
   description = Column(Text, nullable=True)
   studioID = Column(Integer, nullable=True)