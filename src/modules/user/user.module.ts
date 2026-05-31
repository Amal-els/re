import { Module } from "@nestjs/common";
import { TypeOrmModule } from "@nestjs/typeorm";
import { UserEntity } from "./entities/user.entity";
import { UserService } from "./user.service";
import { PostEntity } from "../presence/post/post.entity";

@Module({
    imports: [TypeOrmModule.forFeature([UserEntity, PostEntity])],
    providers: [UserService],
    controllers: [],
    exports: [UserService]
})
export class UserModule {}