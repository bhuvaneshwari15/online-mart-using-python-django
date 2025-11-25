from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Route /admin/ to custom admin panel
    path('admin/', include(('adminpanel.admin_urls', 'adminpanel'), namespace='adminpanel')),

    path('accounts/', include(('accounts.urls', 'accounts'), namespace='accounts')),
    path('delivery/', include(('delivery.urls', 'delivery'), namespace='delivery')),
    path('', include(('shop.urls', 'shop'), namespace='shop')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
