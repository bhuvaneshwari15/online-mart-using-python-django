from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('admin', 'Admin'),
        ('staff', 'Staff'),
        ('delivery', 'Delivery Staff'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')

    def is_admin_panel_user(self):
        return self.role in {'admin', 'staff'}

    def is_delivery_staff(self):
        return self.role == 'delivery'
