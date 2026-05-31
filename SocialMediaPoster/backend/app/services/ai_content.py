from typing import Dict
from openai import OpenAI
from app.core.config import settings

class AIContentGenerator:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1"
        )

    def _generate_text(self, prompt: str, max_tokens: int) -> str:
        response = self.client.chat.completions.create(
            model=settings.openrouter_model,
            temperature=0.7,
            max_tokens=max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": prompt.strip()
                }
            ]
        )

        return (response.choices[0].message.content or "").strip()

    def generate_linkedin_post(self, video_data: Dict) -> str:
        """Generate LinkedIn-optimized post content"""
        prompt = f"""
        Create a professional LinkedIn post based on this YouTube video.

        Video Title: {video_data.get('title', '')}
        Description: {video_data.get('description', '')[:500]}...
        Transcript: {video_data.get('transcript', '')[:1000] if video_data.get('transcript') else 'Not available'}

        Requirements for LinkedIn post:
        - Professional and engaging tone
        - Include key insights from the video
        - Add relevant hashtags (3-5)
        - Keep under 2000 characters
        - Encourage discussion/engagement
        - Include call-to-action

        Write the post content:
        """
        return self._generate_text(prompt, 1000)

    def generate_instagram_caption(self, video_data: Dict) -> str:
        """Generate Instagram-optimized caption"""
        prompt = f"""
        Create an engaging Instagram caption based on this YouTube video.

        Video Title: {video_data.get('title', '')}
        Description: {video_data.get('description', '')[:300]}...
        Key points: {video_data.get('transcript', '')[:500] if video_data.get('transcript') else 'Not available'}

        Requirements for Instagram caption:
        - Fun and engaging tone
        - Include emojis (2-4 relevant ones)
        - Add relevant hashtags (5-8)
        - Keep under 2200 characters
        - Include call-to-action
        - Make it visually descriptive

        Write the caption:
        """
        return self._generate_text(prompt, 800)

    def generate_twitter_post(self, video_data: Dict) -> str:
        """Generate X/Twitter-optimized post"""
        prompt = f"""
        Create a concise Twitter/X post based on this YouTube video.

        Video Title: {video_data.get('title', '')}
        Description: {video_data.get('description', '')[:200]}...

        Requirements for Twitter post:
        - Concise and punchy (under 280 characters)
        - Include 2-3 relevant hashtags
        - Add emojis if appropriate
        - Include call-to-action
        - Make it shareable and engaging

        Write the tweet:
        """
        return self._generate_text(prompt, 300)

    def generate_platform_content(self, video_data: Dict) -> Dict[str, str]:
        """Generate content for all platforms"""
        return {
            'linkedin': self.generate_linkedin_post(video_data),
            'instagram': self.generate_instagram_caption(video_data),
            'twitter': self.generate_twitter_post(video_data)
        }
