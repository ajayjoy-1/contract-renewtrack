from django.urls import path

from . import views

urlpatterns = [
    path("contracts/", views.ContractList.as_view()),
    path("contracts/<int:pk>/", views.ContractDetail.as_view()),
    path("call-list/", views.CallList.as_view()),
    path("contracts/<int:pk>/followups/", views.AddFollowUp.as_view()),
    path("contracts/<int:pk>/renew/", views.RenewContract.as_view()),
    path("contracts/<int:pk>/lost/", views.MarkLost.as_view()),
    path("dashboard/", views.Dashboard.as_view()),
    path("import/", views.ImportContracts.as_view()),
]