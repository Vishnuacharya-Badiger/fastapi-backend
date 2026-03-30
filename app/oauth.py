import jwt 
from datetime import datetime, timedelta, timezone
from fastapi import Depends, status, HTTPException
from fastapi.security import OAuth2PasswordBearer
from . import scheemas, models, database
from sqlalchemy.orm import Session
from .config import settings

oauth_secheme = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes
REFRESH_TOKEN_DURATION = settings.refresh_token_duration

# creates access token for /login and /refresh endpoints
def create_acess_token(data:dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes=ACESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire, "type":"access"})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

# verifys acess token for get_current_user function
def verify_access_token(token : str, credentials_exception):
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id : str = payload.get("user_id")
        token_type = payload.get("type")

        if id is None:
            raise credentials_exception

        if token_type != "access":
            raise credentials_exception
        
        token_data = scheemas.TokenData(id = str(id), type = token_type)
        
    except jwt.PyJWTError:
        raise credentials_exception
    
    return token_data

# gets the current user and authenticates the current user(using verify_access_token()) for all endpoints where its necessary
def get_current_user(token : str = Depends(oauth_secheme), db : Session = Depends(database.get_db)):
    
    credentials_exception = HTTPException(status_code = status.HTTP_401_UNAUTHORIZED,
        detail="could not validate credentials", headers={"WWW-Authenticate":"Bearer"})
    
    token = verify_access_token(token, credentials_exception)
    user = db.query(models.User).filter(models.User.id == token.id).first()

    return user


# creates refresh tokens
def create_refresh_token(data:dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_DURATION)
    to_encode.update({"exp":expire, "type":"refresh"})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


# decodes refresh token for /refresh endpoint, used to decode the token so its contents can be verified
def decode_refresh_token(token:str, credentials_exception):
        
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    
    except jwt.PyJWTError:
         raise credentials_exception

    return payload
    
    