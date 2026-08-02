from django.contrib import admin
from .models import Donor, NGO, FoodDonation


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "address")


@admin.register(NGO)
class NGOAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "capacity_kg")


@admin.register(FoodDonation)
class FoodDonationAdmin(admin.ModelAdmin):
    list_display = ("description", "donor", "food_type", "quantity_kg", "freshness_score", "status", "created_at")
    list_filter = ("status", "food_type")
