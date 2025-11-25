from django.urls import path
from . import admin_views

app_name = "adminpanel"

urlpatterns = [
    path("", admin_views.dashboard, name="dashboard"),

    # Products
    path("products/", admin_views.product_list, name="products"),
    path("products/add/", admin_views.product_create, name="product_add"),
    path("products/<int:pk>/edit/", admin_views.product_update, name="product_edit"),
    path("products/<int:pk>/delete/", admin_views.product_delete, name="product_delete"),

    # Categories
    path("categories/", admin_views.category_list, name="categories"),
    path("categories/add/", admin_views.category_create, name="category_add"),
    path("categories/<int:pk>/edit/", admin_views.category_update, name="category_edit"),
    path("categories/<int:pk>/delete/", admin_views.category_delete, name="category_delete"),

    # Orders
    path("orders/", admin_views.order_list, name="orders"),
    path("orders/<int:pk>/", admin_views.order_detail, name="order_detail"),
    path("orders/<int:pk>/status/", admin_views.order_update_status, name="order_update_status"),
    path("orders/<int:pk>/assign/", admin_views.order_assign_delivery, name="order_assign"),

    # Customers & staff
    path("customers/", admin_views.customer_list, name="customers"),
    path("staff/", admin_views.staff_list, name="staff"),

    # Reports
    path("reports/", admin_views.reports, name="reports"),
]
