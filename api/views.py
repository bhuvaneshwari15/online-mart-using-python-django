# api/views.py
from rest_framework import viewsets, permissions
from shop.models import Product, Order
from .serializers import ProductSerializer, OrderSerializer

class IsAdminPanelUser(permissions.BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_admin_panel_user", lambda: False)())

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminPanelUser]


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAdminPanelUser]
