from fastapi import FastAPI, HTTPException, status, Depends, Response, APIRouter, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from .. import models, scheemas, utils, oauth
from ..database import get_db
import cloudinary.uploader
import logging # 1. Import logging

# 2. Set up the logger for the users router
logger = logging.getLogger(__name__)

router = APIRouter(prefix = "/Users", tags = ["Users"])

# creating users
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=scheemas.UserOut)
def create_user(user:scheemas.UserCreate, db:Session = Depends(get_db)):

   # Fetch an account if EITHER the username OR the email matches
    existing_account = db.query(models.User).filter(
        or_(
            func.lower(models.User.username) == func.lower(user.username),
            func.lower(models.User.email) == func.lower(user.email)
        )).first()

    # If we found a match, figure out exactly which one caused the collision
    if existing_account:
        if existing_account.username.lower() == user.username.lower():
            logger.warning(f"Signup blocked: Username '{user.username}' is already taken")
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken, try another one")
        else:
            logger.warning(f"Signup blocked: Email '{user.email}' is already taken")
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account with this email already exists")

    # hash user password and store it back in user.password
    hashed_password = utils.hash(user.password)
    user.password = hashed_password

    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # INFO LOG: Track growth! A new runner joined the app.
    logger.info(f"Successfully created new user account with ID: {new_user.id}")

    return new_user


# Retrive 1 user by id
@router.get("/{id}")
def get_user(id:int, db: Session = Depends(get_db))-> scheemas.UserOut:
    # we have the response model as the type hint at the end of the function decleration.

    user = db.query(models.User).filter(models.User.id == id).first()

    if not user:
        # WARNING LOG: Track potential scraping of user IDs
        logger.warning(f"Fetch failed: Requested missing user ID {id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    else:
        return user
    

# upload a profile picture
@router.post("/{id}/image", response_model = scheemas.UserOut)
def upload_profile_picture(
    id:int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)):

    user_query = db.query(models.User).filter(models.User.id == id)
    user = user_query.first()

    if not user:
        # WARNING LOG: Track suspicious image upload attempts
        logger.warning(f"Upload failed: Attempted to upload profile picture for missing user ID {id}")
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail="user not found")
    
    try:
        result = cloudinary.uploader.upload(file.file)
        image_url = result.get("secure_url")
    
    except Exception as e:
        # ERROR LOG: Catch cloud failures before the server crashes
        logger.error(f"Cloudinary profile picture upload failed for user {id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="profile picture upload failed")
    
    user_query.update({"profile_image_url":image_url}, synchronize_session=False)
    db.commit()

    # INFO LOG: Confirm successful profile update
    logger.info(f"User {id} successfully updated their profile picture")

    return user_query.first()

@router.put("/password", status_code=status.HTTP_200_OK)
def change_password(password_data:scheemas.PassowrdChange,
                    db:Session = Depends(get_db), 
                    current_user:int = Depends(oauth.get_current_user)):
    
    user_query = db.query(models.User).filter(models.User.id == current_user.id)
    user = user_query.first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    if not utils.verify(password_data.old_password, user.password): #current_user.password also works instead of user.password
        logger.warning(f"Security: Failed password change attempt for user {current_user.id}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect old password")

    new_hashed_password = utils.hash(password_data.new_password)
    
    user_query.update({"password" : new_hashed_password}, synchronize_session=False)
    db.commit()

    logger.info(f"User {current_user.id} successfully changed their password.")

    return {"message": "Password updated successfully"}
