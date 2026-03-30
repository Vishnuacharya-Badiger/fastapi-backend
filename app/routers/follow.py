from fastapi import APIRouter, Response, HTTPException, status, Depends
from sqlalchemy.orm import Session
from .. import models, scheemas, database, oauth
import logging

router = APIRouter(prefix="/follow", tags=["Follow"])

logger = logging.getLogger(__name__)

@router.post("/", status_code=status.HTTP_201_CREATED)
def follow_user(follow: scheemas.FollowUser, db: Session = Depends(database.get_db),
                current_user: int = Depends(oauth.get_current_user)):
    
    user_to_follow = db.query(models.User).filter(models.User.id == follow.followed_id).first()

    if not user_to_follow:
        logger.warning(f"Follow failed: User {current_user.id} tried to follow a missing user {follow.followed_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User Not Found")
    
    if follow.followed_id == current_user.id:
        logger.warning(f"Action bounced: User {current_user.id} tried to follow themself")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized action")
    
    follow_query = db.query(models.Follow).filter(
        models.Follow.follower_id == current_user.id,
        models.Follow.followed_id == follow.followed_id
    )
    found_follow = follow_query.first()


    if follow.dir == 1:
        if found_follow:
            logger.warning(f"Action bounced: User {current_user.id} tried to double-follow user {follow.followed_id}")
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="You already follow this User")
        
        new_follow = models.Follow(follower_id=current_user.id, followed_id=follow.followed_id)
        db.add(new_follow)
        db.commit()

        logger.info(f"User {current_user.id} successfully followed user {follow.followed_id}")
        return {"message": "Successfully followed user"}
    
    else:
        if not found_follow:
            logger.warning(f"Action bounced: User {current_user.id} tried to unfollow user {follow.followed_id} without following them first")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="You do not follow this User")

        follow_query.delete(synchronize_session=False)
        db.commit()

        logger.info(f"User {current_user.id} successfully unfollowed {follow.followed_id}")
        return {"message": "Successfully unfollowed user"}
    

    