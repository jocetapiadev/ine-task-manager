from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TaskViewSet, validation_stats

router = DefaultRouter()
router.register(r"tasks", TaskViewSet, basename="task")

urlpatterns = [
    path("", include(router.urls)),
    path("stats/", validation_stats, name="validation-stats"),
]
