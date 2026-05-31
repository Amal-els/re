import { Injectable, HttpException, HttpStatus, Logger } from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
import { firstValueFrom } from 'rxjs';
import { CreateSocialPostDto } from './dto/create-social-post.dto';

@Injectable()
export class SocialMediaService {
  private readonly logger = new Logger(SocialMediaService.name);

  constructor(
    private readonly httpService: HttpService,
    private readonly configService: ConfigService,
  ) {}

  private get baseUrl(): string {
    return this.configService.get<string>(
      'SOCIAL_POSTER_URL',
      'http://localhost:8000',
    );
  }

  // ─── Generate posts from a YouTube URL ───────────────────────────────────────
  async generatePost(dto: CreateSocialPostDto) {
    try {
      const { data } = await firstValueFrom(
        this.httpService.post(`${this.baseUrl}/api/v1/youtube/extract`, {
          youtube_url: dto.youtubeUrl,
        }),
      );
      return data;
    } catch (error) {
      this.logger.error('Failed to generate social post', error?.message);
      throw new HttpException(
        'Social poster service unavailable',
        HttpStatus.BAD_GATEWAY,
      );
    }
  }

  // ─── Publish a generated post to a specific platform ─────────────────────────
  async publishPost(postId: number, platform: string) {
    try {
      const { data } = await firstValueFrom(
        this.httpService.post(
          `${this.baseUrl}/api/v1/youtube/publish/${postId}/${platform}`,
        ),
      );
      return data;
    } catch (error) {
      this.logger.error(`Failed to publish to ${platform}`, error?.message);
      throw new HttpException(
        `Failed to publish to ${platform}`,
        HttpStatus.BAD_GATEWAY,
      );
    }
  }

  // ─── Get all generated posts history ─────────────────────────────────────────
  async getAllPosts() {
    try {
      const { data } = await firstValueFrom(
        this.httpService.get(`${this.baseUrl}/api/v1/posts/posts`),
      );
      return data;
    } catch (error) {
      this.logger.error('Failed to fetch posts', error?.message);
      throw new HttpException(
        'Could not retrieve posts',
        HttpStatus.BAD_GATEWAY,
      );
    }
  }

  // ─── Get a single post by ID ──────────────────────────────────────────────────
  async getPostById(postId: number) {
    try {
      const { data } = await firstValueFrom(
        this.httpService.get(`${this.baseUrl}/api/v1/posts/posts/${postId}`),
      );
      return data;
    } catch (error) {
      throw new HttpException('Post not found', HttpStatus.NOT_FOUND);
    }
  }

  // ─── Delete a post ────────────────────────────────────────────────────────────
  async deletePost(postId: number) {
    try {
      const { data } = await firstValueFrom(
        this.httpService.delete(
          `${this.baseUrl}/api/v1/posts/posts/${postId}`,
        ),
      );
      return data;
    } catch (error) {
      throw new HttpException('Failed to delete post', HttpStatus.BAD_GATEWAY);
    }
  }
}