from django.urls import path

from . import views

urlpatterns = [
    path("contracts/", views.ContractList.as_view()),
    path("contracts/<int:pk>/", views.ContractDetail.as_view()),
    path("call-list/", views.CallList.as_view()),
]