from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Appliance, Contract, Customer


class ContractRuleTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_user("tester"))
        self.today = timezone.localdate()
        self.customer = Customer.objects.create(name="Test", phone="9000000000")
        self.appliance = Appliance.objects.create(name="AC")

    def make(self, days_left, **extra):
        expiry = self.today + timedelta(days=days_left)
        return Contract.objects.create(
            customer=self.customer, appliance=self.appliance,
            start_date=expiry - timedelta(days=364), expiry_date=expiry,
            amount=1000, **extra,
        )

    def test_renew_creates_new_row(self):
        old = self.make(5)
        response = self.client.post(f"/api/contracts/{old.id}/renew/", {"amount": 1200})
        old.refresh_from_db()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(old.status, "renewed")
        self.assertEqual(old.renewal.start_date, old.expiry_date + timedelta(days=1))

    def test_early_renewal_is_blocked(self):
        contract = self.make(45)
        response = self.client.post(f"/api/contracts/{contract.id}/renew/", {"amount": 1200})
        self.assertEqual(response.status_code, 400)

    def test_closed_contract_cannot_be_renewed(self):
        contract = self.make(5, status="lost")
        response = self.client.post(f"/api/contracts/{contract.id}/renew/", {"amount": 1200})
        self.assertEqual(response.status_code, 400)

    def test_call_list_hides_future_call_date(self):
        self.make(5, next_call_date=self.today + timedelta(days=2))
        response = self.client.get("/api/call-list/")
        self.assertEqual(response.data["count"], 0)

    def test_login_is_required(self):
        self.client.force_authenticate(None)
        response = self.client.get("/api/dashboard/")
        self.assertEqual(response.status_code, 401)