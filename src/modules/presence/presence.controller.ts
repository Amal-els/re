import {
  Controller,
  Post,
  Get,
  Delete,
  Param,
  Body,
  ParseIntPipe,
  UseGuards,
  HttpCode,
  HttpStatus,
} from '@nestjs/common';
import { SocialMediaService } from './presence.service';
import { CreateSocialPostDto } from './dto/create-social-post.dto';
// 👇 Use CareerMate's existing auth guard — adjust import path as needed
// import { JwtAuthGuard } from '../../auth/guards/jwt-auth.guard';

@Controller('presence/social-media')
// @UseGuards(JwtAuthGuard)   // ← uncomment once you confirm the guard path
export class SocialMediaController {
  constructor(private readonly socialMediaService: SocialMediaService) {}

  // POST /presence/social-media/generate
  @Post('generate')
  @HttpCode(HttpStatus.CREATED)
  generate(@Body() dto: CreateSocialPostDto) {
    return this.socialMediaService.generatePost(dto);
  }

  // POST /presence/social-media/publish/:postId/:platform
  @Post('publish/:postId/:platform')
  publish(
    @Param('postId', ParseIntPipe) postId: number,
    @Param('platform') platform: string,
  ) {
    return this.socialMediaService.publishPost(postId, platform);
  }

  // GET /presence/social-media/posts
  @Get('posts')
  getAll() {
    return this.socialMediaService.getAllPosts();
  }

  // GET /presence/social-media/posts/:id
  @Get('posts/:id')
  getOne(@Param('id', ParseIntPipe) id: number) {
    return this.socialMediaService.getPostById(id);
  }

  // DELETE /presence/social-media/posts/:id
  @Delete('posts/:id')
  @HttpCode(HttpStatus.NO_CONTENT)
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.socialMediaService.deletePost(id);
  }
}