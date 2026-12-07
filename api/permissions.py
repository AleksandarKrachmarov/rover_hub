from rest_framework.permissions import BasePermission


class IsProjectCreator(BasePermission):
    message = 'Only the project creator can view this project summary.'

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and obj.creator == request.user)