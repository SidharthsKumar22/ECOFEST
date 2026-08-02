from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from donations.models import Donor, NGO, FoodDonation
from donations.ml.predict import predict_freshness


class Command(BaseCommand):
    help = "Seeds the database with sample donors, NGOs, and food donations (Vadodara area)."

    def handle(self, *args, **kwargs):
        Donor.objects.all().delete()
        NGO.objects.all().delete()
        FoodDonation.objects.all().delete()

        donors = [
            Donor.objects.create(name="Green Leaf Restaurant", phone="9000000001",
                                  latitude=22.3072, longitude=73.1812, address="Alkapuri, Vadodara"),
            Donor.objects.create(name="Sunrise Bakery", phone="9000000002",
                                  latitude=22.3150, longitude=73.1900, address="Sayajigunj, Vadodara"),
            Donor.objects.create(name="Fresh Mart Grocers", phone="9000000003",
                                  latitude=22.2950, longitude=73.1700, address="Fatehgunj, Vadodara"),
        ]

        ngos = [
            NGO.objects.create(name="Anna Seva Foundation", phone="9111111111",
                                latitude=22.3010, longitude=73.1850, address="Vadodara", capacity_kg=100),
            NGO.objects.create(name="Hope Shelter Trust", phone="9111111112",
                                latitude=22.3100, longitude=73.1750, address="Vadodara", capacity_kg=60),
        ]

        now = timezone.now()
        sample_donations = [
            (donors[0], "cooked", "Vegetable biryani trays", 12, now - timedelta(hours=1), 8),
            (donors[0], "cooked", "Leftover paneer curry", 5, now - timedelta(hours=3), 15),
            (donors[1], "bakery", "Assorted bread loaves", 20, now - timedelta(hours=10), 22),
            (donors[1], "bakery", "Unsold pastries", 8, now - timedelta(hours=30), 20),
            (donors[2], "produce", "Surplus tomatoes & spinach", 15, now - timedelta(hours=20), 6),
            (donors[2], "dairy", "Milk packets nearing date", 10, now - timedelta(hours=18), 5),
            (donors[2], "packaged", "Rice & dal packets", 25, now - timedelta(hours=100), 25),
        ]

        for donor, food_type, desc, qty, prepared_at, temp in sample_donations:
            hours_since = max(0.0, (now - prepared_at).total_seconds() / 3600)
            score, hours_left = predict_freshness(food_type, hours_since, temp)
            FoodDonation.objects.create(
                donor=donor, food_type=food_type, description=desc, quantity_kg=qty,
                prepared_at=prepared_at, storage_temp_c=temp,
                freshness_score=score, safe_hours_remaining=hours_left,
                status="expired" if score <= 0 else "available",
            )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(donors)} donors, {len(ngos)} NGOs, {len(sample_donations)} donations."
        ))
