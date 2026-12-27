import os

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from contracts.importer import import_contracts
from contracts.models import Appliance, Contract


class Command(BaseCommand):
    def handle(self, *args, **options):
        for name in ["AC", "Washing machine", "Water purifier"]:
            Appliance.objects.get_or_create(name__iexact=name, defaults={"name": name})

        demo_password = os.getenv("DEMO_PASSWORD")
        if demo_password:
            user, _ = User.objects.get_or_create(username="demo")
            user.set_password(demo_password)
            user.save()

        admin_password = os.getenv("ADMIN_PASSWORD")
        if admin_password and not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "", admin_password)

        if not Contract.objects.exists():
            import_contracts(settings.BASE_DIR / "sample_contracts.xlsx")