from django.urls import path, include
from rest_framework import routers

from social_media.views import (TagViewSet,
                                CreateUserView,
                                ProfileViewSet,
                                FollowViewSet,
                                MediaViewSet,
                                PostViewSet,
                                LikeViewSet,
                                CommentViewSet)

router = routers.DefaultRouter()
router.register("tags", TagViewSet)
router.register("profiles", ProfileViewSet)
router.register("followers", FollowViewSet)
router.register("media", MediaViewSet)
router.register("posts", PostViewSet)
router.register("likes", LikeViewSet)
router.register("comments", CommentViewSet)

app_name = "social-media"

urlpatterns = [
    path("", include(router.urls)),
    path("users/", CreateUserView.as_view(), name="create-user")
]
