from fastapi import APIRouter, HTTPException, status, Depends, Response
from sqlalchemy.orm import Session
from fastapi.security.oauth2 import OAuth2PasswordRequestForm

from .. import database, scheemas, models, utils, oauth


router = APIRouter(tags=["Authentication"])


@router.post("/login", response_model= scheemas.Token)
def login(user_crediantials:OAuth2PasswordRequestForm = Depends(), db:Session = Depends(database.get_db)):
    
    user = db.query(models.User).filter(models.User.email == user_crediantials.username).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")
    
    if not utils.verify(user_crediantials.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    access_token = oauth.create_acess_token(data={"user_id":user.id})

    return {"access_token" : access_token, "token_type" : "bearer"}


    



