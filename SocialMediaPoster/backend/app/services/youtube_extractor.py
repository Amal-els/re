import re
from typing import Optional, Dict, Any
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi
from app.core.config import settings

class YouTubeExtractor:
    def __init__(self):
        self.youtube = build('youtube', 'v3', developerKey=settings.youtube_api_key)

    def extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from YouTube URL"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com\/v\/([a-zA-Z0-9_-]{11})'
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def get_video_details(self, video_id: str) -> Dict[str, Any]:
        """Get video title, description, and metadata"""
        try:
            request = self.youtube.videos().list(
                part='snippet',
                id=video_id
            )
            response = request.execute()

            if not response['items']:
                raise ValueError(f"Video with ID {video_id} not found")

            video = response['items'][0]['snippet']
            return {
                'title': video['title'],
                'description': video['description'],
                'channel_title': video['channelTitle'],
                'published_at': video['publishedAt'],
                'thumbnail_url': video['thumbnails'].get('high', {}).get('url', ''),
                'tags': video.get('tags', [])
            }
        except Exception as e:
            raise ValueError(f"Failed to get video details: {str(e)}")

    def get_transcript(self, video_id: str) -> Optional[str]:
        """Get video transcript if available"""
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            # Combine transcript text
            full_transcript = ' '.join([entry['text'] for entry in transcript])
            return full_transcript
        except Exception:
            # Transcript not available or other error
            return None

    def extract_content(self, youtube_url: str) -> Dict[str, Any]:
        """Extract all available content from YouTube video"""
        video_id = self.extract_video_id(youtube_url)
        if not video_id:
            raise ValueError("Invalid YouTube URL")

        video_details = self.get_video_details(video_id)
        transcript = self.get_transcript(video_id)

        return {
            'video_id': video_id,
            'url': youtube_url,
            **video_details,
            'transcript': transcript
        }