from django.utils import timezone
from rest_framework import serializers
from .models import Contract, Customer, FollowUp, Appliance
from .importer import clean_phone

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ["id", "name", "phone", "address"]

class FollowUpSerializer(serializers.ModelSerializer):
    outcome = serializers.ChoiceField(choices=["no_answer", "call_later", "interested"])
    next_call_date = serializers.DateField(write_only=True, required=False)

    class Meta:
        model = FollowUp
        fields = ["id", "outcome", "note", "next_call_date", "created_at"]

    def validate_next_call_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("Next call date cannot be in the past.")
        return value


class ContractSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    appliance = serializers.CharField(source="appliance.name", read_only=True)
    days_left = serializers.IntegerField(read_only=True)
    is_lapsed = serializers.BooleanField(read_only=True)

    class Meta:
        model = Contract
        fields = [
            "id", "customer", "appliance", "start_date", "expiry_date",
            "amount", "status", "next_call_date", "lost_reason",
            "days_left", "is_lapsed",
        ]


class ContractDetailSerializer(ContractSerializer):
    followups = serializers.SerializerMethodField()

    class Meta(ContractSerializer.Meta):
        fields = ContractSerializer.Meta.fields + ["followups"]

    def get_followups(self, contract):
        items = contract.followups.order_by("-created_at")
        return FollowUpSerializer(items, many=True).data


class RenewSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=1)


class LostSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=200)
    

class ApplianceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appliance
        fields = ["id", "name"]


class NewContractSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20)
    address = serializers.CharField(required=False, allow_blank=True)
    appliance = serializers.PrimaryKeyRelatedField(queryset=Appliance.objects.all())
    start_date = serializers.DateField()
    amount = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=1)

    def validate_phone(self, value):
        try:
            return clean_phone(value)
        except ValueError as error:
            raise serializers.ValidationError(str(error))