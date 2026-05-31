from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func

from app.core.database import Base


class SocialAccount(Base):
    __tablename__ = "social_accounts"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String(50), nullable=False, index=True)
    account_id = Column(String(255))
    username = Column(String(255))
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text)
    token_expires_at = Column(DateTime(timezone=True))
    metadata_json = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class OAuthState(Base):
    __tablename__ = "oauth_states"

    state = Column(String(255), primary_key=True, index=True)
    platform = Column(String(50), nullable=False, index=True)
    code_verifier = Column(Text)
    post_id = Column(Integer)
    auto_publish = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
