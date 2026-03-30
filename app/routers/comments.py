from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from ..import scheemas, database, models, oauth
import logging
from typing import List

router = APIRouter(prefix="/comments", tags=['Comments'])

logger = logging.getLogger(__name__)

#create a comment
@router.post("/{post_id}",status_code=status.HTTP_201_CREATED, response_model=scheemas.CommentOut)
def create_comment(post_id:int, comment:scheemas.CommentCreate, current_user:int = Depends(oauth.get_current_user),
                   db:Session = Depends(database.get_db)):
    
    post = db.query(models.Post).filter(models.Post.id == post_id).first()

    if not post:
        # Use the variable from your function's path parameter instead
        logger.warning(f"Fetch failed: Requested a post that does not exist {id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    
    new_comment = models.Comment(user_id = current_user.id, post_id = post_id, **comment.model_dump())
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    logger.info(f"User {current_user.id} Sucessfully commentd on Post {post_id}")

    return new_comment

# get comments on a post
@router.get("/{post_id}", response_model = List[scheemas.CommentOut])
def fetch_comments(post_id:int, db:Session = Depends(database.get_db), current_user:int = Depends(oauth.get_current_user)):
    comments:list = db.query(models.Comment).filter(models.Comment.post_id == post_id).all()

    logger.info(f"User {current_user.id} Sucessfully retrived the comments for the post {post_id}")

    return comments

#delete comment uing id
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_comment_by_id(id:int, db:Session = Depends(database.get_db), current_user:int = Depends(oauth.get_current_user)):

    comment_query = db.query(models.Comment).filter(models.Comment.id == id)
    comment = comment_query.first()

    if not comment:
        logger.warning(f"User {current_user.id} tried to retrive a comment taht doesn't exist")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment does not exist")

    if comment.user_id != current_user.id:
        logger.warning(f"User {current_user.id} tried to delet a comment {id} which belongs to user {comment.user_id}")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action.")

    comment_query.delete(synchronize_session=False)
    db.commit()

    logger.info(f"User {current_user.id} sucessfully deleted a comment {id}")

    return Response(status_code=status.HTTP_204_NO_CONTENT)

