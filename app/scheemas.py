from typing import Annotated, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime

# ==========================================
# USERS
# ==========================================

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    username:str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    # Made optional so new users don't crash the app
    profile_image_url: Optional[str] = None 
    username:str

    # The modern Pydantic V2 standard!
    model_config = ConfigDict(from_attributes=True) 

# ==========================================
# POSTS
# ==========================================
class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True
    # 1. We add it here! It trickles down to everything else.
    media_url: Optional[str] = None 

class PostCreate(PostBase):
    pass # This now secretly has title, content, published, AND media_url

class Post(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner: UserOut 
    # 2. We DELETE media_url from here, because it already inherited it from PostBase!

    model_config = ConfigDict(from_attributes=True) 

class PostOut(BaseModel):
    Post: Post
    votes: int

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# AUTHENTICATION
# ==========================================

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[str] = None
    type: Optional[str] = None

class TokenRefresh(BaseModel):
    refresh_token : str
    
# ==========================================
# VOTE
# ==========================================

class Vote(BaseModel):
    post_id: int
    dir: Annotated[int, Field(strict=True, ge=0, le=1)]


# ========================================
#   COMMENTS
# ========================================

class CommentBase(BaseModel):
    content:str

class CommentCreate(CommentBase):
    pass

class CommentOut(CommentBase):
    id:int
    user_id:int
    post_id:int
    created_at:datetime

    model_config = ConfigDict(from_attributes=True)


# ======================================
# follow
# ======================================

class FollowUser(BaseModel):
    followed_id:int
    dir:int


# =====================================
# change password
# =====================================

class PassowrdChange(BaseModel):
    old_password:str
    new_password:str

