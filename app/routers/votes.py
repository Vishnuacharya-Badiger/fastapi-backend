from fastapi import FastAPI, HTTPException, status, Depends, Response, APIRouter
from sqlalchemy.orm import Session
from .. import scheemas, database, models, oauth

router = APIRouter(prefix="/vote", tags=['Vote'])

@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote: scheemas.Vote, db: Session = Depends(database.get_db), 
         current_user: int = Depends(oauth.get_current_user)):
    
    # check if the post exixt, if not raise exception
    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f"Post with id {vote.post_id} does not exist.")

    # query to check if user has already voted on the post
    vote_query = db.query(models.Vote).filter(models.Vote.post_id == vote.post_id,
                                              models.Vote.user_id == current_user.id)

    found_vote = vote_query.first()

    # if user wants to vote, check if user has already voted raise exception
    if vote.dir == 1:
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User has already voted on this post")
        
        #if user hasn't already voted, add a new vote
        new_vote = models.Vote(post_id = vote.post_id, user_id = current_user.id)
        db.add(new_vote)
        db.commit()

        return {"message" : "sucessfully added vote"}
    
    # delete/remove vote
    else:    
        # check if vote exists, if not raise exception
        if not found_vote:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vote does not exist")
        
        # if vote exixsts delete the vote
        vote_query.delete(synchronize_session=False)
        db.commit()

        return{"message" : "Sucessfully deleted vote"}
    

