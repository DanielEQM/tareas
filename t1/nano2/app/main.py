from fastapi import FastAPI, Depends, HTTPException
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional
from . import models
from .database import engine, getDB
import requests

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def root():
   return {"mensaje": "microservicio de Estudios de Animación levantado"}

@app.get("/studios")
def getStudios(expand: Optional[str] = None, db: Session = Depends(getDB)):
   studios = db.query(models.Studio).all()
   if expand == "animes":
      template = [{"id": studio.id, "name": studio.name, "established": studio.established} for studio in studios]
      for studio in template:
         url = f"http://nano1:80/animes?studioID={studio["id"]}"
         r = requests.get(url, timeout=10).json()
         studio["animes"] = r
      studios = template
   return studios

@app.get("/studios/{studioID}")
def getStudiosID(studioID: int, expand: Optional[str] = None, db: Session = Depends(getDB)):
   studio = db.query(models.Studio).filter(models.Studio.id == studioID).first()
   if not studio:
      raise HTTPException(status_code=404, detail="studio no encontrado")
   if expand == "animes":
      template = {"id": studio.id, "name": studio.name, "established": studio.established}
      url = f"http://nano1:80/animes?studioID={studioID}"
      r = requests.get(url, timeout=10).json()
      template["animes"] = r
      studio = template
   return studio


@app.post("/studios")
def createStudio(
         name: str,
         established: date = None,
         db: Session = Depends(getDB) ):
   newStudio = models.Studio(name=name, established=established)
   db.add(newStudio)
   try:
      db.commit()
   except IntegrityError:
      db.rollback()
      raise HTTPException(status_code=409, detail="Ya existe un Studio con este nombre")
   db.refresh(newStudio)
   return newStudio

@app.delete("/studios/{studioID}")
def deleteStudio(studioID: int, db: Session = Depends(getDB)):
   studio = db.query(models.Studio).filter(models.Studio.id == studioID).first()
   if not studio:
      raise HTTPException(status_code=404, detail="Studio no encontrado")
   db.delete(studio)
   db.commit()
   return {"mensaje": "Estudio Eliminado"}