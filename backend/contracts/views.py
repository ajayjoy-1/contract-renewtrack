from datetime import timedelta
from django.db.models import Case, Q, Value, When, Count
from django.utils import timezone
from rest_framework import filters, generics
from .models import Contract, FollowUp, Appliance, Customer
from .serializers import (ContractDetailSerializer,ContractSerializer,FollowUpSerializer,LostSerializer,RenewSerializer,ApplianceSerializer,NewContractSerializer)
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser
from .importer import import_contracts


def get_active_contract(pk):
    contract = get_object_or_404(Contract.objects.select_for_update(), pk=pk)
    if contract.status != Contract.Status.ACTIVE:
        raise ValidationError("This contract is already closed.")
    return contract


def one_year_end(start):
    try:
        next_year = start.replace(year=start.year + 1)
    except ValueError:  # start is 29 February
        next_year = start.replace(year=start.year + 1, month=3, day=1)
    return next_year - timedelta(days=1)


class ContractList(generics.ListAPIView):
    queryset = Contract.objects.select_related("customer", "appliance").order_by("expiry_date", "id")
    serializer_class = ContractSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["customer__name", "customer__phone"]

    def get_queryset(self):
        queryset = super().get_queryset()
        wanted = self.request.query_params.get("status")
        today = timezone.localdate()

        if wanted == "active":
            return queryset.filter(status=Contract.Status.ACTIVE, expiry_date__gte=today)
        if wanted == "lapsed":
            return queryset.filter(status=Contract.Status.ACTIVE, expiry_date__lt=today)
        if wanted in (Contract.Status.RENEWED, Contract.Status.LOST):
            return queryset.filter(status=wanted)
        return queryset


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


class AddFollowUp(APIView):
    @transaction.atomic
    def post(self, request, pk):
        contract = get_active_contract(pk)
        serializer = FollowUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contract.next_call_date = serializer.validated_data.pop("next_call_date", None)
        contract.save()
        serializer.save(contract=contract)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class RenewContract(APIView):
    @transaction.atomic
    def post(self, request, pk):
        old = get_active_contract(pk)
        if old.days_left > 30:
            raise ValidationError("Renewal opens 30 days before expiry.")
        serializer = RenewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        today = timezone.localdate()
        start = old.expiry_date + timedelta(days=1) if old.expiry_date >= today else today

        new = Contract.objects.create(
            customer=old.customer,
            appliance=old.appliance,
            start_date=start,
            expiry_date=one_year_end(start),
            amount=serializer.validated_data["amount"],
            previous_contract=old,
        )
        old.status = Contract.Status.RENEWED
        old.next_call_date = None
        old.save()
        FollowUp.objects.create(contract=old, outcome=FollowUp.Outcome.RENEWED)
        return Response(ContractSerializer(new).data, status=status.HTTP_201_CREATED)


class MarkLost(APIView):
    @transaction.atomic
    def post(self, request, pk):
        contract = get_active_contract(pk)
        serializer = LostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reason = serializer.validated_data["reason"]
        contract.status = Contract.Status.LOST
        contract.lost_reason = reason
        contract.next_call_date = None
        contract.save()
        FollowUp.objects.create(contract=contract, outcome=FollowUp.Outcome.LOST, note=reason)
        return Response(ContractSerializer(contract).data)


class Dashboard(APIView):
    def get(self, request):
        today = timezone.localdate()
        active = Contract.objects.filter(status=Contract.Status.ACTIVE)

        def expiring_within(days):
            return active.filter(
                expiry_date__range=(today, today + timedelta(days=days))
            ).count()

        lapsed = active.filter(expiry_date__lt=today).count()
        renewed = Contract.objects.filter(status=Contract.Status.RENEWED).count()
        lost = Contract.objects.filter(status=Contract.Status.LOST).count()

        decided = renewed + lost + lapsed
        renewal_rate = round(renewed * 100 / decided) if decided else None

        loss_reasons = (
            Contract.objects.filter(status=Contract.Status.LOST)
            .values("lost_reason")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        return Response({
            "expiring_7": expiring_within(7),
            "expiring_15": expiring_within(15),
            "expiring_30": expiring_within(30),
            "lapsed": lapsed,
            "renewal_rate": renewal_rate,
            "loss_reasons": list(loss_reasons),
        })
    


class ImportContracts(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request):
        file = request.FILES.get("file")
        if not file or not file.name.lower().endswith(".xlsx"):
            raise ValidationError("Please upload an .xlsx file.")
        if file.size > 2 * 1024 * 1024:
            raise ValidationError("File must be under 2 MB.")
        try:
            result = import_contracts(file)
        except Exception as error:
            raise ValidationError(f"Could not read the file: {error}")
        return Response(result)


class ApplianceList(generics.ListAPIView):
    queryset = Appliance.objects.order_by("name")
    serializer_class = ApplianceSerializer
    pagination_class = None


class AddContract(APIView):
    @transaction.atomic
    def post(self, request):
        serializer = NewContractSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        customer, _ = Customer.objects.get_or_create(
            phone=data["phone"],
            defaults={"name": data["name"], "address": data.get("address", "")},
        )
        start = data["start_date"]
        if customer.contracts.filter(appliance=data["appliance"], start_date=start).exists():
            raise ValidationError("This contract already exists.")

        contract = Contract.objects.create(
            customer=customer, appliance=data["appliance"],
            start_date=start, expiry_date=one_year_end(start), amount=data["amount"],
        )
        return Response(ContractSerializer(contract).data, status=status.HTTP_201_CREATED)    