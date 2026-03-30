from fastapi import FastAPI, status, HTTPException, Depends, Response, APIRouter, File, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import oauth
from .. import models, scheemas, oauth
from ..database import get_db
from typing import List, Optional
import cloudinary.uploader
import logging
from ..services import recommendations

router = APIRouter(prefix = "/posts", tags = ["Posts"])

logger = logging.getLogger(__name__)


# Retrieves all posts OR posts by a specific user
@router.get("/", response_model=List[scheemas.PostOut])
def get_posts(
    db: Session = Depends(get_db), 
    current_user: int = Depends(oauth.get_current_user),
    limit: int = 10, 
    skip: int = 0, 
    search: Optional[str] = "",
    user_id: Optional[int] = None, 
    feed_type: Optional[str] = "trending"
):

    # 2. Start building the base query (without the .all() at the end!)
    posts_query = db.query(models.Post, func.count(models.Vote.post_id).label("votes"))\
        .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True)\
        .group_by(models.Post.id)\
        .filter(models.Post.title.contains(search))
    
    # 3. THE PROFILE FILTER: If a user_id was passed in the URL, filter the posts!
    if user_id:
        user = db.query(models.User).filter(models.User.id == user_id).first()

        if not user:
            logger.warning(f"User {current_user} tried to acess a user that does not exist {user_id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        posts_query = posts_query.filter(models.Post.owner_id == user_id)\
            .order_by(models.Post.created_at.desc())\
            .limit(limit).offset(skip)
        
        posts = posts_query.all()

        return posts

    if feed_type == "network":
        vip_authors = recommendations.calculate_favorite_authors(db=db, current_user_id=current_user.id)

        if not vip_authors:
            return []
        
        posts_query = posts_query.filter(models.Post.owner_id.in_(vip_authors))

    # 4. Finish the query with sorting, limits, and execution
        posts = posts_query.order_by(models.Post.id).limit(limit).offset(skip).all()
    
        return posts

    if feed_type == "trending":
        return recommendations.get_trending_posts(db, limit, skip, search)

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
        logger.warning(f"Fetch failed: User{current_user.id} requested a missing post{id}")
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

    logger.info(f"User{current_user.id}, sucessfully created a post{new_post.id}")

    return new_post

# upload media
@router.post("/upload-media", status_code=status.HTTP_201_CREATED)

def upload_media(file:UploadFile = File(...)):

    try:
        result = cloudinary.uploader.upload(file.file, resource_type = "auto")
        media_url = result.get("secure_url")

    except Exception as e:
        logger.error(f"Cloudinary upload failed {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Upload failed")

    return {"media_url": media_url}



# delete a post
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id:int, db: Session = Depends(get_db), 
                current_user : int = Depends(oauth.get_current_user)):
    
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()

    # 1. Does the post exist?
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id:{id}, does not exist")
    
    # 2. Does this user own the post?
    if post.owner_id != current_user.id:
        logger.warning(f"Security: User {current_user.id} tried to delete a post that belongs to {post.owner_id}")
        raise HTTPException(status_code = status.HTTP_403_FORBIDDEN, 
                            detail = "Not authorized to perform requested action.")
    
    # 3. THE CLEAN SWEEP: If the post has media, destroy it in the cloud first!
    if post.media_url:
        try:
            # Slices the URL to get just the random ID at the end
            # e.g., turns ".../v1774444690/abc123xyz.png" into "abc123xyz"
            public_id = post.media_url.split("/")[-1].split(".")[0]
            
            # Fire the destroy command to Cloudinary
            cloudinary.uploader.destroy(public_id)
        except Exception as e:
            # We just print the error to the terminal. 
            # We don't crash the app, because we still want the user to be able to delete their post!
            logger.error(f"Cloudinary deletion failed for post {id}: {e}")

    # 4. Finally, delete the post from your PostgreSQL database
    post_query.delete(synchronize_session = False)
    db.commit()

    logger.info(f"User {current_user.id} Sucessfully deleted a post {id}")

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
        logger.warning(f"Security: User {current_user.id} attempted to edit post {id} owned by user {db_post.owner_id}")
        raise HTTPException(status_code = status.HTTP_403_FORBIDDEN,
                            detail = "Not authorized to perform requested action.")
    
    post_query.update(post.model_dump(), synchronize_session = False)
    db.commit()
    return post_query.first()

