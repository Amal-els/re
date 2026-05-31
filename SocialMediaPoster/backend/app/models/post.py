from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    youtube_url = Column(String(500), nullable=False)
    youtube_title = Column(String(500))
    youtube_description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(50), default="pending")  # pending, approved, published, failed

    # Relationship to platform posts
    platform_posts = relationship("PlatformPost", back_populates="post")

class PlatformPost(Base):
    __tablename__ = "platform_posts"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    platform = Column(String(50), nullable=False)  # linkedin, instagram, twitter
    content_text = Column(Text)
    visual_url = Column(Text)
    published_url = Column(String(500))
    published_at = Column(DateTime(timezone=True))
    status = Column(String(50), default="generated")  # generated, published, failed

    # Relationship back to post
    post = relationship("Post", back_populates="platform_posts")
