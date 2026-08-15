from rest_framework import permissions


class IsOwnerOrAdmin(permissions.BasePermission): ## only booking's owner or staff may touch it
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return obj.user == request.user


class IsAdminOrReadOnly(permissions.BasePermission): ## all can read only staff can write
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)