from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any
from app.core.database import get_db
from app.services.youtube_extractor import YouTubeExtractor
from app.services.ai_content import AIContentGenerator
from app.services.visual_generator import VisualGenerator
from app.services.n8n_client import N8nClient
from app.services.social_publisher import SocialAuthRequiredError, SocialPublisher
from app.models.post import Post, PlatformPost

router = APIRouter()

class YouTubeURL(BaseModel):
    url: str

class PostResponse(BaseModel):
    id: int
    youtube_url: str
    youtube_title: str
    status: str
    platform_posts: list

@router.post("/extract", response_model=Dict[str, Any])
async def extract_youtube_content(
    youtube_url: YouTubeURL,
    db: Session = Depends(get_db),
):
    """Extract content from YouTube URL and generate posts"""
    try:
        # Extract YouTube content
        extractor = YouTubeExtractor()
        video_data = extractor.extract_content(youtube_url.url)

        # Generate AI content
        ai_generator = AIContentGenerator()
        content = ai_generator.generate_platform_content(video_data)

        # Generate visuals
        visual_generator = VisualGenerator()
        visuals = visual_generator.generate_platform_visuals(video_data)

        # Save to database
        db_post = Post(
            youtube_url=youtube_url.url,
            youtube_title=video_data.get('title'),
            youtube_description=video_data.get('description'),
            status="generated"
        )
        db.add(db_post)
        db.commit()
        db.refresh(db_post)

        # Save platform posts
        platform_posts = []
        for platform, text in content.items():
            visual_url = visuals.get(platform)
            db_platform_post = PlatformPost(
                post_id=db_post.id,
                platform=platform,
                content_text=text,
                visual_url=visual_url,
                status="generated"
            )
            db.add(db_platform_post)
            platform_posts.append({
                "platform": platform,
                "content_text": text,
                "visual_url": visual_url,
                "status": "generated"
            })

        db.commit()

        # Trigger n8n workflow, sending extracted info and generated content
        n8n_client = N8nClient()
        n8n_payload = {
            "video_data": video_data,
            "generated_content": platform_posts,
            "post_id": db_post.id
        }
        n8n_result = await n8n_client.trigger_workflow(n8n_payload)
        await n8n_client.close()

        return {
            "post_id": db_post.id,
            "video_data": video_data,
            "generated_content": platform_posts,
            "n8n_response": n8n_result
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/publish/{post_id}/{platform}")
async def publish_to_platform(
    post_id: int,
    platform: str,
    db: Session = Depends(get_db),
):
    """Publish generated post to specific platform"""
    try:
        # Get the platform post
        platform_post = db.query(PlatformPost).filter(
            PlatformPost.post_id == post_id,
            PlatformPost.platform == platform,
        ).first()

        if not platform_post:
            raise HTTPException(status_code=404, detail="Post not found")

        result = await SocialPublisher(db).publish(platform_post)

        if result.get("manual_fallback"):
            return {
                "status": "manual_required",
                "message": result.get("message"),
                "fallback_url": result.get("fallback_url"),
            }

        # Update status
        platform_post.status = "published"
        platform_post.published_url = result.get("published_url")
        db.commit()

        return {"status": "published", "published_url": result.get("published_url")}

    except SocialAuthRequiredError as e:
        raise HTTPException(
            status_code=409,
            detail={
                "message": f"Connect your {platform} account to publish.",
                "auth_url": e.auth_url,
                "platform": e.platform,
            },
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
