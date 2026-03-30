from fastapi import APIRouter, HTTPException, status, Depends, Response
from sqlalchemy.orm import Session
from fastapi.security.oauth2 import OAuth2PasswordRequestForm

from .. import database, scheemas, models, utils, oauth

router = APIRouter(tags=["Authentication"])

# login with acess token, returns acess token, refresh token
@router.post("/login", response_model= scheemas.Token)
def login(user_crediantials:OAuth2PasswordRequestForm = Depends(), db:Session = Depends(database.get_db)):
    
    user = db.query(models.User).filter(models.User.email == user_crediantials.username).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")
    
    if not utils.verify(user_crediantials.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    access_token = oauth.create_acess_token(data={"user_id":user.id})
    refresh_token = oauth.create_refresh_token(data={"user_id":user.id})

    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


#login with refresh token, returns access token, refresh token
@router.post("/refresh", response_model = scheemas.Token)
def login_with_refresh_token(token: scheemas.TokenRefresh , db:Session = Depends(database.get_db)):
   
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials" )
    
    payload = oauth.decode_refresh_token(token.refresh_token, credentials_exception)
    
    user_id = payload.get("user_id")
    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    
    type = payload.get("type")

    if type != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    new_access_token = oauth.create_acess_token(data={"user_id":user_id})
    
    return {
        "access_token":new_access_token,
        "refresh_token":token.refresh_token,
        "token_type":"bearer"
    }

