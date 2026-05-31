from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.services.social_publisher import SocialPublisher


router = APIRouter()


@router.get("/accounts")
async def get_social_accounts(db: Session = Depends(get_db)):
    return SocialPublisher(db).get_accounts()


@router.get("/connect/{platform}")
async def get_connect_url(
    platform: str,
    post_id: int | None = Query(default=None),
    auto_publish: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    try:
        auth_url = SocialPublisher(db).get_auth_url(platform, post_id=post_id, auto_publish=auto_publish)
        return {"auth_url": auth_url}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/callback/{platform}")
async def social_callback(platform: str, code: str, state: str, db: Session = Depends(get_db)):
    try:
        result = await SocialPublisher(db).handle_callback(platform, code, state)
        query = urlencode(
            {
                "platform": result["platform"],
                "connected": "1",
                "post_id": result.get("post_id") or "",
                "auto_publish": "1" if result.get("auto_publish") else "0",
            }
        )
        return RedirectResponse(f"{settings.frontend_base_url}/social/callback?{query}")
    except Exception as exc:
        query = urlencode({"platform": platform, "error": str(exc)})
        return RedirectResponse(f"{settings.frontend_base_url}/social/callback?{query}")
