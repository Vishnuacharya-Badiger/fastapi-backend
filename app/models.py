from typing import Optional
from sqlalchemy import String, text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base
from datetime import datetime

class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column()
    content: Mapped[str] = mapped_column()
    published: Mapped[bool] = mapped_column(server_default = text("TRUE"))
    created_at:Mapped[datetime] = mapped_column(server_default=text("now()"))
    owner_id:Mapped[int] = mapped_column(ForeignKey("users.id", ondelete = "CASCADE"))
    owner:Mapped["User"] = relationship("User")

    media_url:Mapped[Optional[str]] = mapped_column(String, nullable=True)

    


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password:Mapped[str] = mapped_column()
    created_at:Mapped[datetime] = mapped_column(server_default=text("now()"))
    username:Mapped[str] = mapped_column(unique=True, nullable=False)
    profile_image_url:Mapped[Optional[str]] = mapped_column(String, nullable=True)


class Vote(Base):
    __tablename__ = "votes"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)


class Comment(Base):
    __tablename__ = "comments"
    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column()
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete = "CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete = "CASCADE"))
    created_at:Mapped[datetime] = mapped_column(server_default=text("now()"))



class Follow(Base):
    __tablename__ = "follow"
    follower_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    followed_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)


