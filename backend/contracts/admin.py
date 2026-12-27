from django.contrib import admin

from .models import Appliance, Contract, Customer, FollowUp

admin.site.register(Customer)
admin.site.register(Contract)
admin.site.register(FollowUp)
admin.site.register(Appliance)