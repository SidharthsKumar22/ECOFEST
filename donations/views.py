from django.shortcuts import render
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Donor, NGO, FoodDonation
from .serializers import DonorSerializer, NGOSerializer, FoodDonationSerializer
from .ml.predict import predict_freshness


def map_dashboard(request):
    """Renders the pickup-coordination dashboard with the live Leaflet map."""
    return render(request, "donations/dashboard.html")


class DonorViewSet(viewsets.ModelViewSet):
    queryset = Donor.objects.all()
    serializer_class = DonorSerializer


class NGOViewSet(viewsets.ModelViewSet):
    queryset = NGO.objects.all()
    serializer_class = NGOSerializer


class FoodDonationViewSet(viewsets.ModelViewSet):
    queryset = FoodDonation.objects.all().select_related("donor", "claimed_by")
    serializer_class = FoodDonationSerializer

    def perform_create(self, serializer):
        instance = serializer.save()
        self._score_freshness(instance)

    def _score_freshness(self, instance: FoodDonation):
        hours_since_prep = max(
            0.0, (timezone.now() - instance.prepared_at).total_seconds() / 3600
        )
        score, hours_remaining = predict_freshness(
            instance.food_type, hours_since_prep, instance.storage_temp_c
        )
        instance.freshness_score = score
        instance.safe_hours_remaining = hours_remaining
        if score <= 0:
            instance.status = "expired"
        instance.save(update_fields=["freshness_score", "safe_hours_remaining", "status"])

    @action(detail=True, methods=["post"])
    def rescore(self, request, pk=None):
        """Recompute freshness on demand (e.g. dashboard refresh / cron job)."""
        instance = self.get_object()
        self._score_freshness(instance)
        return Response(self.get_serializer(instance).data)

    @action(detail=True, methods=["post"])
    def claim(self, request, pk=None):
        """An NGO claims a donation for pickup."""
        instance = self.get_object()
        ngo_id = request.data.get("ngo_id")
        try:
            ngo = NGO.objects.get(pk=ngo_id)
        except NGO.DoesNotExist:
            return Response({"error": "NGO not found"}, status=status.HTTP_404_NOT_FOUND)

        if instance.status != "available":
            return Response({"error": "Donation is no longer available"}, status=status.HTTP_400_BAD_REQUEST)

        instance.claimed_by = ngo
        instance.status = "claimed"
        instance.save(update_fields=["claimed_by", "status"])
        return Response(self.get_serializer(instance).data)

    @action(detail=True, methods=["post"])
    def mark_picked_up(self, request, pk=None):
        instance = self.get_object()
        instance.status = "picked_up"
        instance.save(update_fields=["status"])
        return Response(self.get_serializer(instance).data)
