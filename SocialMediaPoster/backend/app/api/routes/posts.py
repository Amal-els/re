from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.post import Post, PlatformPost

router = APIRouter()

@router.get("/posts")
async def get_posts(db: Session = Depends(get_db)):
    """Get all posts with their platform posts"""
    posts = db.query(Post).all()
    result = []

    for post in posts:
        platform_posts = db.query(PlatformPost).filter(
            PlatformPost.post_id == post.id
        ).all()

        result.append({
            "id": post.id,
            "youtube_url": post.youtube_url,
            "youtube_title": post.youtube_title,
            "status": post.status,
            "created_at": post.created_at,
            "platform_posts": [
                {
                    "platform": pp.platform,
                    "content_text": pp.content_text,
                    "visual_url": pp.visual_url,
                    "published_url": pp.published_url,
                    "status": pp.status,
                    "published_at": pp.published_at
                } for pp in platform_posts
            ]
        })

    return result

@router.get("/posts/{post_id}")
async def get_post(post_id: int, db: Session = Depends(get_db)):
    """Get specific post with platform posts"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    platform_posts = db.query(PlatformPost).filter(
        PlatformPost.post_id == post_id
    ).all()

    return {
        "id": post.id,
        "youtube_url": post.youtube_url,
        "youtube_title": post.youtube_title,
        "youtube_description": post.youtube_description,
        "status": post.status,
        "created_at": post.created_at,
        "platform_posts": [
            {
                "platform": pp.platform,
                "content_text": pp.content_text,
                "visual_url": pp.visual_url,
                "published_url": pp.published_url,
                "status": pp.status,
                "published_at": pp.published_at
            } for pp in platform_posts
        ]
    }

@router.delete("/posts/{post_id}")
async def delete_post(post_id: int, db: Session = Depends(get_db)):
    """Delete a post and its platform posts"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Delete platform posts first
    db.query(PlatformPost).filter(PlatformPost.post_id == post_id).delete()

    # Delete main post
    db.delete(post)
    db.commit()

    return {"message": "Post deleted successfully"}
