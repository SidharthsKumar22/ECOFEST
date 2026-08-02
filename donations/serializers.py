from rest_framework import serializers

from .models import Donor, NGO, FoodDonation


class DonorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Donor
        fields = "__all__"


class NGOSerializer(serializers.ModelSerializer):
    class Meta:
        model = NGO
        fields = "__all__"


class FoodDonationSerializer(serializers.ModelSerializer):
    donor_name = serializers.CharField(source="donor.name", read_only=True)
    donor_lat = serializers.FloatField(source="donor.latitude", read_only=True)
    donor_lng = serializers.FloatField(source="donor.longitude", read_only=True)

    class Meta:
        model = FoodDonation
        fields = [
            "id", "donor", "donor_name", "donor_lat", "donor_lng",
            "claimed_by", "food_type", "description", "quantity_kg",
            "prepared_at", "storage_temp_c",
            "freshness_score", "safe_hours_remaining",
            "status", "created_at",
        ]
        read_only_fields = ["freshness_score", "safe_hours_remaining", "status", "created_at"]
