from django.db import models


class Donor(models.Model):
    """A restaurant, event, or individual donating surplus food."""
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    address = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.name


class NGO(models.Model):
    """An NGO / shelter that can pick up and redistribute food."""
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    address = models.CharField(max_length=255, blank=True)
    capacity_kg = models.FloatField(default=0)

    def __str__(self):
        return self.name


class FoodDonation(models.Model):
    """A single surplus-food listing posted by a donor."""

    FOOD_TYPES = [
        ("cooked", "Cooked Meal"),
        ("bakery", "Bakery"),
        ("produce", "Fresh Produce"),
        ("dairy", "Dairy"),
        ("packaged", "Packaged / Dry Goods"),
    ]

    STATUS_CHOICES = [
        ("available", "Available"),
        ("claimed", "Claimed"),
        ("picked_up", "Picked Up"),
        ("expired", "Expired"),
    ]

    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name="donations")
    claimed_by = models.ForeignKey(
        NGO, on_delete=models.SET_NULL, null=True, blank=True, related_name="claims"
    )

    food_type = models.CharField(max_length=20, choices=FOOD_TYPES)
    description = models.CharField(max_length=255)
    quantity_kg = models.FloatField()

    prepared_at = models.DateTimeField(help_text="When the food was prepared / harvested")
    storage_temp_c = models.FloatField(help_text="Approx. storage temperature in Celsius")

    freshness_score = models.FloatField(null=True, blank=True, help_text="0-100, predicted by ML model")
    safe_hours_remaining = models.FloatField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.description} ({self.quantity_kg}kg) - {self.donor.name}"
