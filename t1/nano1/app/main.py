from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional
from . import models
from .database import engine, getDB

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def read_root():
   return {"mensaje": "microservicio de Animes levantado"}

@app.get("/animes")
def getAnime(studioID: Optional[int] = None, db: Session = Depends(getDB)):
   query = db.query(models.Anime)
   if studioID is not None:
      query = query.filter(models.Anime.studioID == studioID)
   return query.all()

@app.post("/animes")
def createAnime(
      title: str,
      episodes: int = None,
      averageScore: int = None,
      description: str = None,
      studioID: int = None,            
      db: Session = Depends(getDB) ):
   newAnime = models.Anime(title=title, episodes=episodes, averageScore=averageScore, description=description, studioID=studioID)
   db.add(newAnime)
   try:
      db.commit()
   except IntegrityError:
      db.rollback()
      HTTPException(status_code=409, detail="Anime ya existente")
   db.refresh(newAnime)
   return newAnime

@app.get("/animes/{animeID}")
def getAnimeID(animeID: int, db: Session = Depends(getDB)):
   anime = db.query(models.Anime).filter(models.Anime.id == animeID).first()
   if not anime:
      raise HTTPException(status_code=404, detail="Anime no encontrado")
   return anime
   
   

@app.delete("/animes/{animeID}")
def deleteAnime(animeID: int, db: Session = Depends(getDB)):
   anime = db.query(models.Anime).filter(models.Anime.id == animeID).first()
   if not anime:
      raise HTTPException(status_code=404, detail="Anime no encontrado")
   db.delete(anime)
   db.commit()
   return {"mensaje": "Anime eliminado"}