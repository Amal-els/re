import { Module } from '@nestjs/common';
import { HttpModule } from '@nestjs/axios';
import { ConfigModule } from '@nestjs/config';

// ─── New social media imports ────────────────────────────────────────────────
import { SocialMediaController } from './presence.controller';
import { SocialMediaService } from './presence.service';

@Module({
  imports: [
    HttpModule,       // needed for SocialMediaService HTTP calls
    ConfigModule,     // needed to read SOCIAL_POSTER_URL from .env
  ],
  controllers: [
    SocialMediaController, 
  ],
  providers: [
    SocialMediaService, 
  ],
})
export class PresenceModule {}