from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AboutPageViewSet, TimelineViewSet, CoreValueViewSet, VisionBlockViewSet

router = DefaultRouter()
router.register(r'about-page', AboutPageViewSet, basename='about-page')
router.register(r'timeline', TimelineViewSet, basename="timeline" )
router.register(r"core-value", CoreValueViewSet, basename="corevalue")
router.register(r"vision", VisionBlockViewSet, basename="vision")

urlpatterns = [
    path('', include(router.urls)),
]