from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOwnerProfile(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user