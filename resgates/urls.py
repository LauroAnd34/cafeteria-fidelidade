from rest_framework.routers import DefaultRouter

from .views import ResgateViewSet

router = DefaultRouter()
router.register("resgates", ResgateViewSet, basename="resgate")

urlpatterns = router.urls
