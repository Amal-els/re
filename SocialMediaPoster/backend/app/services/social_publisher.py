import base64
import hashlib
import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.post import PlatformPost
from app.models.social_account import OAuthState, SocialAccount


class SocialAuthRequiredError(Exception):
    def __init__(self, auth_url: str, platform: str):
        super().__init__(f"{platform} account connection required")
        self.auth_url = auth_url
        self.platform = platform


class SocialPublisher:
    X_SCOPES = ["tweet.read", "tweet.write", "users.read", "offline.access"]
    META_SCOPES = [
        "pages_show_list",
        "instagram_basic",
        "instagram_content_publish",
        "business_management",
    ]
    META_API_VERSION = "v23.0"

    def __init__(self, db: Session):
        self.db = db

    def get_accounts(self) -> Dict[str, Dict[str, Any]]:
        accounts = self.db.query(SocialAccount).all()
        payload: Dict[str, Dict[str, Any]] = {}
        for account in accounts:
            payload[account.platform] = {
                "connected": True,
                "username": account.username,
                "account_id": account.account_id,
            }
        for platform in ("instagram", "twitter"):
            payload.setdefault(platform, {"connected": False})
        return payload

    def get_auth_url(self, platform: str, post_id: Optional[int] = None, auto_publish: bool = False) -> str:
        if platform == "twitter":
            return self._build_x_auth_url(post_id, auto_publish)
        if platform == "instagram":
            return self._build_instagram_auth_url(post_id, auto_publish)
        raise ValueError(f"Unsupported platform: {platform}")

    async def handle_callback(self, platform: str, code: str, state: str) -> Dict[str, Any]:
        oauth_state = self.db.query(OAuthState).filter(
            OAuthState.state == state,
            OAuthState.platform == platform,
        ).first()
        if not oauth_state:
            raise ValueError("Invalid or expired OAuth state.")

        try:
            if platform == "twitter":
                return await self._handle_x_callback(oauth_state, code)
            if platform == "instagram":
                return await self._handle_instagram_callback(oauth_state, code)
            raise ValueError(f"Unsupported platform: {platform}")
        finally:
            self.db.delete(oauth_state)
            self.db.commit()

    async def publish(self, platform_post: PlatformPost) -> Dict[str, Any]:
        account = self.db.query(SocialAccount).filter(SocialAccount.platform == platform_post.platform).first()
        if not account:
            raise SocialAuthRequiredError(
                self.get_auth_url(platform_post.platform, post_id=platform_post.post_id, auto_publish=True),
                platform_post.platform,
            )

        if platform_post.platform == "twitter":
            return await self._publish_to_x(account, platform_post)
        if platform_post.platform == "instagram":
            return await self._publish_to_instagram(account, platform_post)
        raise ValueError(f"Unsupported platform: {platform_post.platform}")

    def _build_x_auth_url(self, post_id: Optional[int], auto_publish: bool) -> str:
        if not settings.x_client_id or not settings.x_redirect_uri:
            raise ValueError("X OAuth is not configured. Set X_CLIENT_ID and X_REDIRECT_URI.")

        verifier = secrets.token_urlsafe(64)
        challenge = self._code_challenge(verifier)
        state = secrets.token_urlsafe(32)
        self._store_oauth_state("twitter", state, verifier, post_id, auto_publish)

        params = {
            "response_type": "code",
            "client_id": settings.x_client_id,
            "redirect_uri": settings.x_redirect_uri,
            "scope": " ".join(self.X_SCOPES),
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        return f"https://twitter.com/i/oauth2/authorize?{urlencode(params)}"

    def _build_instagram_auth_url(self, post_id: Optional[int], auto_publish: bool) -> str:
        if not settings.instagram_app_id or not settings.instagram_redirect_uri:
            raise ValueError("Instagram OAuth is not configured. Set INSTAGRAM_APP_ID and INSTAGRAM_REDIRECT_URI.")

        state = secrets.token_urlsafe(32)
        self._store_oauth_state("instagram", state, None, post_id, auto_publish)
        params = {
            "client_id": settings.instagram_app_id,
            "redirect_uri": settings.instagram_redirect_uri,
            "scope": ",".join(self.META_SCOPES),
            "response_type": "code",
            "state": state,
        }
        return f"https://www.facebook.com/{self.META_API_VERSION}/dialog/oauth?{urlencode(params)}"

    async def _handle_x_callback(self, oauth_state: OAuthState, code: str) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            token_response = await client.post(
                "https://api.x.com/2/oauth2/token",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": settings.x_redirect_uri,
                    "client_id": settings.x_client_id,
                    "code_verifier": oauth_state.code_verifier,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            token_response.raise_for_status()
            token_data = token_response.json()

            me_response = await client.get(
                "https://api.x.com/2/users/me",
                headers={"Authorization": f"Bearer {token_data['access_token']}"},
            )
            me_response.raise_for_status()
            me = me_response.json().get("data", {})

        account = self._upsert_account(
            platform="twitter",
            account_id=me.get("id"),
            username=me.get("username"),
            access_token=token_data["access_token"],
            refresh_token=token_data.get("refresh_token"),
            expires_in=token_data.get("expires_in"),
            metadata={},
        )
        return {
            "platform": "twitter",
            "username": account.username,
            "post_id": oauth_state.post_id,
            "auto_publish": oauth_state.auto_publish,
        }

    async def _handle_instagram_callback(self, oauth_state: OAuthState, code: str) -> Dict[str, Any]:
        if not settings.instagram_app_secret:
            raise ValueError("Instagram OAuth is not configured. Set INSTAGRAM_APP_SECRET.")

        async with httpx.AsyncClient(timeout=30.0) as client:
            token_response = await client.get(
                f"https://graph.facebook.com/{self.META_API_VERSION}/oauth/access_token",
                params={
                    "client_id": settings.instagram_app_id,
                    "client_secret": settings.instagram_app_secret,
                    "redirect_uri": settings.instagram_redirect_uri,
                    "code": code,
                },
            )
            token_response.raise_for_status()
            token_data = token_response.json()

            pages_response = await client.get(
                f"https://graph.facebook.com/{self.META_API_VERSION}/me/accounts",
                params={
                    "access_token": token_data["access_token"],
                    "fields": "id,name,access_token,instagram_business_account{id,username}",
                },
            )
            pages_response.raise_for_status()
            pages = pages_response.json().get("data", [])

        page = next((item for item in pages if item.get("instagram_business_account")), None)
        if not page:
            raise ValueError("Instagram publishing requires a Business or Creator account connected to a Facebook Page.")

        ig_account = page["instagram_business_account"]
        metadata = {
            "page_id": page.get("id"),
            "page_name": page.get("name"),
            "page_access_token": page.get("access_token"),
            "instagram_business_account_id": ig_account.get("id"),
        }
        account = self._upsert_account(
            platform="instagram",
            account_id=ig_account.get("id"),
            username=ig_account.get("username"),
            access_token=token_data["access_token"],
            refresh_token=None,
            expires_in=token_data.get("expires_in"),
            metadata=metadata,
        )
        return {
            "platform": "instagram",
            "username": account.username,
            "post_id": oauth_state.post_id,
            "auto_publish": oauth_state.auto_publish,
        }

    async def _publish_to_x(self, account: SocialAccount, platform_post: PlatformPost) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.x.com/2/tweets",
                headers={"Authorization": f"Bearer {account.access_token}"},
                json={"text": platform_post.content_text},
            )
            if response.status_code == 402:
                return {
                    "manual_fallback": True,
                    "fallback_url": self._build_x_intent_url(platform_post.content_text),
                    "message": "X API posting requires paid access for this app. Review and post manually in the X composer.",
                }

            response.raise_for_status()
            payload = response.json().get("data", {})

        tweet_id = payload.get("id")
        published_url = f"https://x.com/{account.username}/status/{tweet_id}" if tweet_id and account.username else None
        return {"published_url": published_url, "external_id": tweet_id}

    async def _publish_to_instagram(self, account: SocialAccount, platform_post: PlatformPost) -> Dict[str, Any]:
        if not platform_post.visual_url or platform_post.visual_url.startswith("data:"):
            raise ValueError("Instagram publishing requires a publicly hosted image URL. Debug placeholder images cannot be published.")

        metadata = self._load_metadata(account)
        page_access_token = metadata.get("page_access_token")
        ig_user_id = metadata.get("instagram_business_account_id")
        if not page_access_token or not ig_user_id:
            raise ValueError("Connected Instagram account is missing publishing metadata. Reconnect the account.")

        async with httpx.AsyncClient(timeout=30.0) as client:
            create_response = await client.post(
                f"https://graph.facebook.com/{self.META_API_VERSION}/{ig_user_id}/media",
                params={
                    "image_url": platform_post.visual_url,
                    "caption": platform_post.content_text,
                    "access_token": page_access_token,
                },
            )
            create_response.raise_for_status()
            creation_id = create_response.json().get("id")

            publish_response = await client.post(
                f"https://graph.facebook.com/{self.META_API_VERSION}/{ig_user_id}/media_publish",
                params={
                    "creation_id": creation_id,
                    "access_token": page_access_token,
                },
            )
            publish_response.raise_for_status()
            media_id = publish_response.json().get("id")

            permalink_response = await client.get(
                f"https://graph.facebook.com/{self.META_API_VERSION}/{media_id}",
                params={"fields": "permalink", "access_token": page_access_token},
            )
            permalink_response.raise_for_status()
            published_url = permalink_response.json().get("permalink")

        return {"published_url": published_url, "external_id": media_id}

    def _store_oauth_state(
        self,
        platform: str,
        state: str,
        code_verifier: Optional[str],
        post_id: Optional[int],
        auto_publish: bool,
    ) -> None:
        oauth_state = OAuthState(
            state=state,
            platform=platform,
            code_verifier=code_verifier,
            post_id=post_id,
            auto_publish=auto_publish,
        )
        self.db.add(oauth_state)
        self.db.commit()

    def _upsert_account(
        self,
        platform: str,
        account_id: Optional[str],
        username: Optional[str],
        access_token: str,
        refresh_token: Optional[str],
        expires_in: Optional[int],
        metadata: Dict[str, Any],
    ) -> SocialAccount:
        account = self.db.query(SocialAccount).filter(SocialAccount.platform == platform).first()
        if not account:
            account = SocialAccount(platform=platform, access_token=access_token)
            self.db.add(account)

        account.account_id = account_id
        account.username = username
        account.access_token = access_token
        account.refresh_token = refresh_token
        account.metadata_json = json.dumps(metadata)
        account.token_expires_at = (
            datetime.now(timezone.utc) + timedelta(seconds=expires_in)
            if expires_in
            else None
        )
        self.db.commit()
        self.db.refresh(account)
        return account

    def _load_metadata(self, account: SocialAccount) -> Dict[str, Any]:
        if not account.metadata_json:
            return {}
        try:
            return json.loads(account.metadata_json)
        except json.JSONDecodeError:
            return {}

    def _code_challenge(self, verifier: str) -> str:
        digest = hashlib.sha256(verifier.encode("utf-8")).digest()
        return base64.urlsafe_b64encode(digest).decode("utf-8").rstrip("=")

    def _build_x_intent_url(self, text: Optional[str]) -> str:
        params = {"text": text or ""}
        return f"https://twitter.com/intent/tweet?{urlencode(params)}"
