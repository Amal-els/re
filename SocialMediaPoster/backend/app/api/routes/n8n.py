from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from app.services.n8n_client import N8nClient

router = APIRouter()

class WebhookData(BaseModel):
    video_data: Dict[str, Any]
    action: str

class PublishData(BaseModel):
    platform: str
    content: Dict[str, Any]
    action: str

@router.post("/webhook")
async def n8n_webhook(webhook_data: WebhookData):
    """Receive webhook from n8n workflow"""
    try:
        if webhook_data.action == "content_generated":
            # Handle content generation completion
            return {"status": "received", "action": "content_generated"}

        elif webhook_data.action == "post_published":
            # Handle successful publishing
            return {"status": "received", "action": "post_published"}

        else:
            return {"status": "unknown_action", "action": webhook_data.action}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/test-workflow")
async def test_n8n_workflow():
    """Test n8n workflow connection"""
    try:
        n8n_client = N8nClient()
        test_data = {
            "video_data": {"test": True},
            "action": "test"
        }
        result = await n8n_client.trigger_workflow(test_data)
        await n8n_client.close()
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))