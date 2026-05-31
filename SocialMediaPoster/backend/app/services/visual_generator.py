import base64
from io import BytesIO
from typing import Dict
from huggingface_hub import InferenceClient
from app.core.config import settings

class VisualGenerator:
    def __init__(self):
        self.client = None
        if not settings.debug:
            client_kwargs = {"api_key": settings.huggingface_api_key}
            if settings.huggingface_provider:
                client_kwargs["provider"] = settings.huggingface_provider

            self.client = InferenceClient(**client_kwargs)

    def _placeholder_image(self, video_data: Dict, platform_label: str) -> str:
        title = (video_data.get("title") or "AI Social Media Poster").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        short_title = title[:80]
        svg = f"""
        <svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
          <defs>
            <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#0f172a"/>
              <stop offset="100%" stop-color="#1d4ed8"/>
            </linearGradient>
          </defs>
          <rect width="1024" height="1024" fill="url(#bg)"/>
          <circle cx="840" cy="180" r="140" fill="rgba(255,255,255,0.08)"/>
          <circle cx="180" cy="860" r="180" fill="rgba(255,255,255,0.08)"/>
          <text x="80" y="140" fill="#93c5fd" font-family="Arial, sans-serif" font-size="42" font-weight="700">{platform_label}</text>
          <text x="80" y="260" fill="#ffffff" font-family="Arial, sans-serif" font-size="56" font-weight="700">
            <tspan x="80" dy="0">Preview Visual</tspan>
            <tspan x="80" dy="84">{short_title}</tspan>
          </text>
          <text x="80" y="860" fill="#dbeafe" font-family="Arial, sans-serif" font-size="34">Debug placeholder image</text>
        </svg>
        """.strip()
        encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        return f"data:image/svg+xml;base64,{encoded}"

    def _generate_image(self, prompt: str) -> str:
        if self.client is None:
            raise ValueError("Remote image generation is disabled in debug mode.")

        image = self.client.text_to_image(
            prompt=prompt.strip(),
            model=settings.huggingface_image_model,
        )
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/png;base64,{encoded}"

    def generate_linkedin_visual(self, video_data: Dict) -> str:
        """Generate LinkedIn-optimized image (1200x627)"""
        if settings.debug:
            return self._placeholder_image(video_data, "LinkedIn")

        prompt = f"""
        Create a professional image for LinkedIn based on this YouTube video content.

        Video Title: {video_data.get('title', '')}
        Description: {video_data.get('description', '')[:200]}...

        Requirements:
        - Professional and clean design
        - Include text overlay with key message
        - Color scheme: professional blues and whites
        - Dimensions optimized for LinkedIn (1200x627)
        - High quality, suitable for professional sharing
        """
        return self._generate_image(prompt)

    def generate_instagram_visual(self, video_data: Dict) -> str:
        """Generate Instagram-optimized image (1080x1080)"""
        if settings.debug:
            return self._placeholder_image(video_data, "Instagram")

        prompt = f"""
        Create an engaging square image for Instagram based on this YouTube video.

        Video Title: {video_data.get('title', '')}
        Description: {video_data.get('description', '')[:200]}...

        Requirements:
        - Vibrant and eye-catching design
        - Square format (1080x1080)
        - Include relevant icons or graphics
        - Colorful and modern aesthetic
        - Include text elements that complement the content
        """
        return self._generate_image(prompt)

    def generate_twitter_visual(self, video_data: Dict) -> str:
        """Generate Twitter/X-optimized image (1200x675)"""
        if settings.debug:
            return self._placeholder_image(video_data, "Twitter / X")

        prompt = f"""
        Create a concise, impactful image for Twitter/X based on this YouTube video.

        Video Title: {video_data.get('title', '')}
        Description: {video_data.get('description', '')[:150]}...

        Requirements:
        - Clean and minimal design
        - Optimized for Twitter's aspect ratio (1200x675)
        - Include key text or quote from content
        - High contrast for readability
        - Professional yet engaging
        """
        return self._generate_image(prompt)

    def generate_platform_visuals(self, video_data: Dict) -> Dict[str, str]:
        """Generate visuals for all platforms"""
        return {
            'linkedin': self.generate_linkedin_visual(video_data),
            'instagram': self.generate_instagram_visual(video_data),
            'twitter': self.generate_twitter_visual(video_data)
        }
