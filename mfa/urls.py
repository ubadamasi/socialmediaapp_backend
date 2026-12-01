from django.urls import path

from . import views

urlpatterns = [
    path("verify/", views.VerifyView.as_view(), name="mfa-verify"),
    path("setup/", views.SetupView.as_view(), name="mfa-setup"),
    path("setup/confirm/", views.SetupConfirmView.as_view(), name="mfa-setup-confirm"),
    path("status/", views.StatusView.as_view(), name="mfa-status"),
    path("recovery-codes/", views.RecoveryCodesView.as_view(), name="mfa-recovery-codes"),
    path("disable/", views.DisableView.as_view(), name="mfa-disable"),
]
