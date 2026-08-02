from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"donors", views.DonorViewSet)
router.register(r"ngos", views.NGOViewSet)
router.register(r"donations", views.FoodDonationViewSet)

urlpatterns = [
    path("", views.map_dashboard, name="dashboard"),
    path("api/", include(router.urls)),
]
