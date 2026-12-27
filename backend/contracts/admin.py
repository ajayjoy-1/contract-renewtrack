from django.contrib import admin

from .models import Contract, Customer, FollowUp

admin.site.register(Customer)
admin.site.register(Contract)
admin.site.register(FollowUp)