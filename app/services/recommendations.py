from sqlalchemy.orm import Session
from ..import models
from datetime import datetime, timedelta, timezone
from sqlalchemy import func, desc


def calculate_favorite_authors(db:Session, current_user_id:int)->list:
    
    #helps us calculate the interactions in the previous 7 days
    one_week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    
    affinity_scores = {}

    # all owner_id's of the posts current user vote on in the past week
    user_votes = db.query(models.Post.owner_id)\
        .join(models.Vote, models.Vote.post_id == models.Post.id)\
        .filter(models.Vote.user_id == current_user_id)\
        .filter(models.Post.created_at >= one_week_ago)\
        .all()

    # all owner_id's of posts current user commented on in the last week 
    user_comments = db.query(models.Post.owner_id)\
        .join(models.Comment, models.Comment.post_id == models.Post.id)\
        .filter(models.Comment.user_id == current_user_id)\
        .filter(models.Post.created_at >= one_week_ago)\
        .all()
    
    for row in user_votes:
        author_id = row.owner_id

        affinity_scores[author_id] = affinity_scores.get(author_id, 0) +1

    for row in user_comments:
        author_id = row.owner_id

        affinity_scores[author_id] = affinity_scores.get(author_id, 0) +3
    
    favorite_authors = []

    for author_id, score in affinity_scores.items():
        if score > 5:
            favorite_authors.append(author_id)

    return favorite_authors

def get_trending_posts(db:Session, limit:int = 10, skip:int = 0, search:str = ""):
    two_days_ago = datetime.now(timezone.utc) - timedelta(days=2)

    # Grab posts, count the votes, and sort them!
    trending_posts = db.query(models.Post, func.count(models.Vote.post_id).label("votes"))\
        .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True)\
        .filter(models.Post.created_at >= two_days_ago)\
        .filter(models.Post.title.contains(search))\
        .group_by(models.Post.id)\
        .order_by(desc("votes"))\
        .limit(limit).offset(skip)\
        .all()

    return trending_posts