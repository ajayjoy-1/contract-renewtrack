from django.db import models
from django.utils import timezone


class Customer(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, unique=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.phone})"


class Contract(models.Model):
    class Appliance(models.TextChoices):
        AC = "ac", "AC"
        WASHING_MACHINE = "washing_machine", "Washing machine"
        PURIFIER = "purifier", "Water purifier"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        RENEWED = "renewed", "Renewed"
        LOST = "lost", "Lost"

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="contracts")
    appliance = models.CharField(max_length=20, choices=Appliance.choices)
    start_date = models.DateField()
    expiry_date = models.DateField()
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    next_call_date = models.DateField(null=True, blank=True)
    lost_reason = models.CharField(max_length=200, blank=True)
    previous_contract = models.OneToOneField(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="renewal"
    )

    @property
    def days_left(self):
        return (self.expiry_date - timezone.localdate()).days

    @property
    def is_lapsed(self):
        return self.status == self.Status.ACTIVE and self.days_left < 0

    def __str__(self):
        return f"{self.customer.name} - {self.get_appliance_display()}"


class FollowUp(models.Model):
    class Outcome(models.TextChoices):
        NO_ANSWER = "no_answer", "No answer"
        CALL_LATER = "call_later", "Call later"
        INTERESTED = "interested", "Interested"
        RENEWED = "renewed", "Renewed"
        LOST = "lost", "Lost"

    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name="followups")
    outcome = models.CharField(max_length=20, choices=Outcome.choices)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)