from rest_framework import permissions

class FarmerListingPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.role == 'farmer'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user == obj.farmer

class WholesalerCartPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.role == 'wholesaler'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user == obj.wholesaler

class OrderPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['farmer', 'wholesaler']

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'wholesaler':
            return request.user == obj.wholesaler
        if request.user.role == 'farmer':
            return request.user == obj.croplisting.farmer
        return False

class PaymentPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['farmer', 'wholesaler']

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'wholesaler':
            return request.user == obj.order.wholesaler
        if request.user.role == 'farmer':
            return request.user == obj.order.croplisting.farmer
        return False

class IsProjectAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'