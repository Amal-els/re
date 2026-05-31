import httpx
from typing import Dict, Any
from app.core.config import settings

class N8nClient:
    def __init__(self):
        self.webhook_url = settings.n8n_webhook_url
        self.client = httpx.AsyncClient(timeout=30.0)

    async def trigger_workflow(self, video_data: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger n8n workflow with video data"""
        payload = dict(video_data)
        payload["action"] = "generate_posts"

        try:
            response = await self.client.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            if not response.content.strip():
                return {"status": "ok", "raw_response": ""}

            try:
                return response.json()
            except ValueError:
                return {
                    "status": "ok",
                    "raw_response": response.text
                }
        except httpx.HTTPError as e:
            raise Exception(f"Failed to trigger n8n workflow: {str(e)}")

    async def trigger_publish(self, platform: str, content: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger publishing workflow for specific platform"""
        payload = {
            "platform": platform,
            "content": content,
            "action": "publish_post"
        }

        publish_url = f"{settings.n8n_webhook_url}/publish"

        try:
            response = await self.client.post(
                publish_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            if not response.content.strip():
                return {"status": "ok", "raw_response": ""}

            try:
                return response.json()
            except ValueError:
                return {
                    "status": "ok",
                    "raw_response": response.text
                }
        except httpx.HTTPError as e:
            raise Exception(f"Failed to publish to {platform}: {str(e)}")

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
