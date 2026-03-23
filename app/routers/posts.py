from fastapi import FastAPI, status, HTTPException, Depends, Response, APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import func

from .. import oauth

from .. import models, scheemas, oauth
from ..database import get_db

from typing import List, Optional

router = APIRouter(prefix = "/posts", tags = ["Posts"])

#Retrives all posts
@router.get("/", response_model=List[scheemas.PostOut])

def get_posts(db: Session = Depends(get_db), current_user : int = Depends(oauth.get_current_user),
              limit:int = 10, skip:int = 0, search: Optional[str] = ""):
    #cursor.execute("""SELECT * FROM posts """)
    #posts = cursor.fetchall()
    
    # posts = db.query(models.Post)\
    #     .filter(models.Post.title.contains(search))\
    #     .order_by(models.Post.id)\
    #     .limit(limit)\
    #     .offset(skip).all()

    posts = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id)\
            .filter(models.Post.title.contains(search))\
            .order_by(models.Post.id)\
            .limit(limit)\
            .offset(skip).all()
    
    return posts

#retrives one post
@router.get("/{id}", response_model=scheemas.PostOut)

def get_post(id:int, db: Session = Depends(get_db), 
             current_user : int = Depends(oauth.get_current_user)):
    # cursor.execute("""SELECT * FROM posts WHERE id = %s""", (str(id), ))
    # post = cursor.fetchone()
    post = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id)\
    .filter(models.Post.id == id).first()
    
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f"post with id:{id} was not found")

    return post


#Create a post
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=scheemas.Post)

def create_posts(post:scheemas.PostCreate, db: Session = Depends(get_db),
                  current_user : int = Depends(oauth.get_current_user)):
    
    # cursor.execute("""INSERT INTO posts (title, content, published) VALUES (%s,%s,%s) RETURNING *""",
    #                (post.title, post.content, post.published))
    # new_post = cursor.fetchone()
    # conn.commit()
    
    new_post = models.Post(owner_id = current_user.id, **post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return new_post

# delete a post
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)

def delete_post(id:int, db: Session = Depends(get_db), 
                current_user : int = Depends(oauth.get_current_user)):
    # cursor.execute("""DELETE FROM posts WHERE id = %s RETURNING *""", str(id),)
    # deleted_post = cursor.fetchone()
    # conn.commit()
    
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()


    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id:{id}, does not exist")
    
    if post.owner_id != current_user.id:
        raise HTTPException(status_code = status.HTTP_403_FORBIDDEN, 
                            Detail = "Not authorized to perform requested action.")
    
    post_query.delete(synchronize_session = False)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)

#update post using id
@router.put("/{id}", response_model=scheemas.Post)

def update_post(id:int, post:scheemas.PostCreate, db: Session = Depends(get_db), 
                current_user : int = Depends(oauth.get_current_user)):
    # cursor.execute("""UPDATE posts SET  title = %s, content = %s, published = %s
    #                WHERE id = %s RETURNING *""", (post.title, post.content, post.published,
    #                str(id)))
    # updated_post = cursor.fetchone()
    # conn.commit()

    post_query = db.query(models.Post).filter(models.Post.id == id)
    db_post = post_query.first()


    if db_post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f"Post with id:{id}, does not exist")
    
    if db_post.owner_id != current_user.id:
        raise HTTPException(status_code = status.HTTP_403_FORBIDDEN,
                            detail = "Not authorized to perform requested action.")
    
    post_query.update(post.model_dump(), synchronize_session = False)
    db.commit()
    return post_query.first()

