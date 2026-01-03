from django.contrib.auth import get_user_model
from rest_framework import viewsets, mixins, generics
from rest_framework.permissions import (IsAuthenticatedOrReadOnly,
                                        IsAuthenticated)

from social_media.models import (Tag,
                                 Profile,
                                 Follow,
                                 Media,
                                 Post,
                                 Like,
                                 Comment)
from social_media.permissions import IsOwnerProfile
from social_media.serializers import (TagSerializer,
                                      UserSerializer,
                                      FollowListSerializer,
                                      FollowDetailSerializer,
                                      MediaSerializer,
                                      ProfileSerializer,
                                      PostDetailSerializer,
                                      PostListSerializer,
                                      LikeSerializer,
                                      CommentSerializer)


class TagViewSet(mixins.ListModelMixin,
                 mixins.CreateModelMixin,
                 mixins.DestroyModelMixin,
                 viewsets.GenericViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = (IsAuthenticatedOrReadOnly,)


class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer
    queryset = get_user_model().objects.all()


class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticatedOrReadOnly()]

        if self.action == "create":
            return [IsAuthenticated()]

        if self.action in ("update", "partial_update", "destroy"):
            return [IsOwnerProfile()]

        return [IsAuthenticatedOrReadOnly()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FollowViewSet(viewsets.ModelViewSet):

    queryset = Follow.objects.select_related(
        "follower__user", "followed__user").all()

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticatedOrReadOnly()]

        if self.action == "create":
            return [IsAuthenticated()]

        if self.action in ("update", "partial_update", "destroy"):
            return [IsOwnerProfile()]

        return [IsAuthenticatedOrReadOnly()]

    def get_serializer_class(self):
        if self.action == "list":
            return FollowListSerializer
        return FollowDetailSerializer

    def perform_create(self, serializer):
        serializer.save(follower=self.request.user.profile)


class MediaViewSet(viewsets.ModelViewSet):
    queryset = Media.objects.all()
    serializer_class = MediaSerializer
    permission_classes = (IsAuthenticated,)


class PostViewSet(viewsets.ModelViewSet):
    queryset = (Post.objects.all().
                select_related("author__user").
                prefetch_related("tags", "media", "likes"))

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticatedOrReadOnly()]

        if self.action == "create":
            return [IsAuthenticated()]

        if self.action in ("update", "partial_update", "destroy"):
            return [IsOwnerProfile()]

        return [IsAuthenticatedOrReadOnly()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user.profile)

    def get_serializer_class(self):
        if self.action == "list":
            return PostListSerializer
        return PostDetailSerializer


class LikeViewSet(viewsets.ModelViewSet):
    queryset = Like.objects.all()
    serializer_class = LikeSerializer
    permission_classes = (IsAuthenticated,)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user.profile)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().select_related("author", "post")
    serializer_class = CommentSerializer
    permission_classes = (IsAuthenticated,)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user.profile)
