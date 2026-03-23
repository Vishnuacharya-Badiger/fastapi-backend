from fastapi import FastAPI, HTTPException, status, Depends, Response, APIRouter
from sqlalchemy.orm import Session

from .. import models, scheemas, utils
from ..database import get_db

router = APIRouter(prefix = "/Users", tags = ["Users"])

#creating users
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=scheemas.UserOut)

def create_user(user:scheemas.UserCreate, db:Session = Depends(get_db)):
    
    #hash user password and store it back in user.password
    hashed_password = utils.hash(user.password)
    user.password = hashed_password

    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

# Retrive 1 user by id
@router.get("/{id}")

def get_user(id:int, db: Session = Depends(get_db))-> scheemas.UserOut:
    #we have the response model as the type hint at the end of the function decleration.

    user = db.query(models.User).filter(models.User.id == id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    else:
        return user