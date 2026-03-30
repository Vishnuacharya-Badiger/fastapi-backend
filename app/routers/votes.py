from fastapi import FastAPI, HTTPException, status, Depends, Response, APIRouter
from sqlalchemy.orm import Session
from .. import scheemas, database, models, oauth
import logging # 1. Import logging

# 2. Set up the logger for the vote router
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/vote", tags=['Vote'])

@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote: scheemas.Vote, db: Session = Depends(database.get_db), 
         current_user: int = Depends(oauth.get_current_user)):
    
    # check if the post exists, if not raise exception
    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()
    if not post:
        # WARNING LOG: Track users or bots trying to interact with deleted/missing posts
        logger.warning(f"Vote failed: User {current_user.id} attempted to vote on missing post {vote.post_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f"Post with id {vote.post_id} does not exist.")

    # query to check if user has already voted on the post
    vote_query = db.query(models.Vote).filter(models.Vote.post_id == vote.post_id,
                                              models.Vote.user_id == current_user.id)

    found_vote = vote_query.first()

    # if user wants to vote, check if user has already voted raise exception
    if vote.dir == 1:
        if found_vote:
            # WARNING LOG: Track double-clicks or spam attempts
            logger.warning(f"Action bounced: User {current_user.id} attempted to double-vote on post {vote.post_id}")
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User has already voted on this post")
        
        # if user hasn't already voted, add a new vote
        new_vote = models.Vote(post_id = vote.post_id, user_id = current_user.id)
        db.add(new_vote)
        db.commit()

        # INFO LOG: Track engagement! 
        logger.info(f"User {current_user.id} successfully upvoted post {vote.post_id}")

        return {"message" : "successfully added vote"}
    
    # delete/remove vote
    else:    
        # check if vote exists, if not raise exception
        if not found_vote:
            # WARNING LOG: Track out-of-sync UI or weird API requests
            logger.warning(f"Action bounced: User {current_user.id} attempted to remove a non-existent vote on post {vote.post_id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vote does not exist")
        
        # if vote exists delete the vote
        vote_query.delete(synchronize_session=False)
        db.commit()

        # INFO LOG: Track engagement removal
        logger.info(f"User {current_user.id} removed their vote on post {vote.post_id}")

        return {"message" : "Successfully deleted vote"}