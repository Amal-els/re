import { IsString, IsUrl, IsOptional, IsArray } from 'class-validator';

export class CreateSocialPostDto {
  @IsUrl()
  youtubeUrl: string;

  @IsOptional()
  @IsArray()
  @IsString({ each: true })
  platforms?: string[]; // ['linkedin', 'instagram', 'twitter']
}