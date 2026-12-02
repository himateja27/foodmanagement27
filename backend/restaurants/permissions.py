from rest_framework.permissions import BasePermission

from accounts.models import User


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role == User.Role.ADMIN)


class IsRestaurantOperator(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role in {User.Role.ADMIN, User.Role.RESTAURANT_OWNER, User.Role.RESTAURANT_STAFF})


class CanManageRestaurant(IsRestaurantOperator):
    def has_object_permission(self, request, view, obj):
        return request.user.role == User.Role.ADMIN or (request.user.role in {User.Role.RESTAURANT_OWNER, User.Role.RESTAURANT_STAFF} and obj.has_member(request.user))
