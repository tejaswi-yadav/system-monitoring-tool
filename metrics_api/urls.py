from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CPUMetricsViewSet,
    MemoryMetricsViewSet,
    DiskMetricsViewSet,
    ProcessMetricsViewSet
)

router = DefaultRouter()
router.register(r'cpu-metrics', CPUMetricsViewSet)
router.register(r'memory-metrics', MemoryMetricsViewSet)
router.register(r'disk-metrics', DiskMetricsViewSet)
router.register(r'process-metrics', ProcessMetricsViewSet)
urlpatterns = [
    path('', include(router.urls)),
]