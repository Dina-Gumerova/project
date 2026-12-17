from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from events.api import ApplicationViewSet, CategoryViewSet, EventViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("events", EventViewSet)
router.register("applications", ApplicationViewSet)

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="swagger")),
    path("admin/", admin.site.urls),
    path("api/token/", TokenObtainPairView.as_view(), name="token"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("api/", include(router.urls)),
]
