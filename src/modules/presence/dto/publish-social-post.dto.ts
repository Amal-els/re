import { IsString, IsNumber } from 'class-validator';

export class PublishSocialPostDto {
  @IsNumber()
  postId: number;

  @IsString()
  platform: string; // 'linkedin' | 'instagram' | 'twitter'
}