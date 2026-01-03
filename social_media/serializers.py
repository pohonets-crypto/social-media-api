from django.contrib.auth import get_user_model
from rest_framework import serializers

from social_media.models import (Tag,
                                 Profile,
                                 Follow,
                                 Media,
                                 Post,
                                 Like,
                                 Comment)


class TagSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tag
        fields = ("id", "name")


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "email", "password")
        extra_kwargs = {"password": {"write_only": True, "min_length": 5}}

    def create(self, validated_data):
        """Create a new user with encrypted password and return it"""
        return get_user_model().objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        """Update a user, set the password correctly and return it"""
        password = validated_data.pop("password", None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()

        return user


class ProfileSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = Profile
        fields = ("id",
                  "user",
                  "bio",
                  "created_at",
                  "updated_at",
                  "avatar",)
        read_only_fields = ("user",)


class FollowListSerializer(serializers.ModelSerializer):
    follower_email = serializers.CharField(
        source="follower.user.email", read_only=True)
    followed_email = serializers.CharField(
        source="followed.user.email", read_only=True)

    class Meta:
        model = Follow
        fields = (
            "id",
            "follower_email",
            "followed_email",
            "created_at",
        )


class FollowDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Follow
        fields = (
            "id",
            "follower",
            "followed",
            "created_at",
        )
        read_only_fields = ("follower",)

    def validate(self, attrs):
        request = self.context.get("request")
        follower = getattr(request.user, "profile", None)
        followed = attrs.get("followed")

        if follower and followed and follower == followed:
            raise serializers.ValidationError(
                "You can't follow yourself"
            )
        return attrs


class MediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = (
            "id",
            "media_file",
            "upload_at"
        )


class PostListSerializer(serializers.ModelSerializer):
    author = ProfileSerializer(read_only=True)
    media = MediaSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "author",
            "media",
            "tags",
            "created_at",
            "updated_at",
            "content",
            "is_published",
        )


class PostDetailSerializer(serializers.ModelSerializer):
    author = ProfileSerializer(read_only=True)
    media_ids = serializers.PrimaryKeyRelatedField(
        queryset=Media.objects.all(),
        many=True,
        write_only=True
    )
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        write_only=True,
        required=False
    )
    media = MediaSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "author",
            "media_ids",
            "media",
            "tag_ids",
            "tags",
            "created_at",
            "updated_at",
            "content",
            "is_published",
        )

    def create(self, validated_data):
        tags = validated_data.pop("tag_ids", [])
        media = validated_data.pop("media_ids")
        post = Post.objects.create(**validated_data)
        post.tags.set(tags)
        post.media.set(media)
        return post


class LikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = (
            "id",
            "author",
            "post",
            "created_at"
        )
        read_only_fields = ("author",)

    def validate(self, attrs):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        profile = getattr(user, "profile", None)
        post = attrs.get("post")
        if profile and post and Like.objects.filter(
                author=profile, post=post).exists():
            raise serializers.ValidationError("You already liked this post")
        return attrs


class CommentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Comment
        fields = (
            "id",
            "content",
            "created_at",
            "updated_at",
            "author",
            "post"
        )
        read_only_fields = ("author",)
