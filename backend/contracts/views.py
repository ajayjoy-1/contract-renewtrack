from datetime import timedelta

from django.db.models import Case, Q, Value, When
from django.utils import timezone
from rest_framework import filters, generics

from .models import Contract
from .serializers import ContractDetailSerializer, ContractSerializer

class ContractList(generics.ListAPIView):
    queryset = Contract.objects.select_related("customer", "appliance").order_by("expiry_date", "id")
    serializer_class = ContractSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["customer__name", "customer__phone"]


class ContractDetail(generics.RetrieveAPIView):
    queryset = Contract.objects.select_related("customer", "appliance")
    serializer_class = ContractDetailSerializer


class CallList(generics.ListAPIView):
    serializer_class = ContractSerializer

    def get_queryset(self):
        today = timezone.localdate()
        return (
            Contract.objects.select_related("customer", "appliance")
            .filter(
                status=Contract.Status.ACTIVE,
                expiry_date__lte=today + timedelta(days=30),
            )
            .filter(Q(next_call_date__isnull=True) | Q(next_call_date__lte=today))
            .order_by(
                Case(When(expiry_date__lt=today, then=Value(1)), default=Value(0)),
                "expiry_date",
                "id",
            )
        )


    