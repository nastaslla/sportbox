from django.urls import path
from .views import (
    PaymentListView,
    PaymentEventListView,
    PublicPaymentEventQRCodeView,
    UserPaymentListView,
    ModeratorPaymentEventListView,
    ModeratorPaymentListView,
    ModeratorPaymentEventAddView,
    ModeratorPaymentEventEditView,
    ModeratorPaymentUploadView, ModeratorPaymentEditView,
)

urlpatterns = [
    path("moderator/payment-events/", ModeratorPaymentEventListView.as_view(), name="payment_event_list_moderator"),
    path("moderator/payment-events/add/", ModeratorPaymentEventAddView.as_view(), name="payment_event_add_moderator"),
    path("moderator/payment-events/<uuid:pk>/edit/", ModeratorPaymentEventEditView.as_view(), name="payment_event_edit_moderator"),
    path("moderator/payments/", ModeratorPaymentListView.as_view(), name="payment_list_moderator"),
    path("moderator/payment/upload/", ModeratorPaymentUploadView.as_view(), name="payment_upload_moderator"),
    path("moderator/payment/<uuid:pk>/edit/", ModeratorPaymentEditView.as_view(), name="payment_edit_moderator"),
    path("payment-events/", PaymentEventListView.as_view(), name="payment_event_list"),
    path("payment/<uuid:pk>/public/", PublicPaymentEventQRCodeView.as_view(), name="payment_public_qr_code"),
    path("payments/", PaymentListView.as_view(), name="payment_list"),
    path("user/<uuid:pk>/payments/", UserPaymentListView.as_view(), name="user_payment_list"),
]
