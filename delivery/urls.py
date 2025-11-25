from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.my_orders, name='orders'),
    path('orders/<int:pk>/delivered/', views.mark_delivered, name='mark_delivered'),
]
