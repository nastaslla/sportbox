from import_export import resources, fields
from server.apps.payments.models import Payment
from django.utils import timezone


class PaymentResource(resources.ModelResource):
    payment_number = fields.Field(attribute="payment_number", column_name="Номер платежа")
    amount = fields.Field(attribute="amount", column_name="Сумма платежа")
    status = fields.Field(attribute="status", column_name="Статус платежа")
    purpose = fields.Field(attribute="purpose", column_name="Назначение платежа")

    user_email = fields.Field(attribute="user__email", column_name="Email пользователя")
    user_full_name = fields.Field(column_name="ФИО пользователя")
    payment_event_name = fields.Field(attribute="payment_event__name", column_name="Название события платежа")
    organization_name = fields.Field(attribute="payment_event__organization__name", column_name="Организация")
    payment_event_amount = fields.Field(attribute="payment_event__amount", column_name="Целевая сумма сбора")

    created_at = fields.Field(attribute="created_at", column_name="Дата создания")
    updated_at = fields.Field(attribute="updated_at", column_name="Дата обновления")


    @staticmethod
    def dehydrate_status(payment):
        status_map = {
            "pending": "Ожидание",
            "paid": "Оплачен",
            "failed": "Ошибка",
        }
        return status_map.get(payment.status, payment.status)

    @staticmethod
    def dehydrate_user_full_name(payment):
        if not payment.user:
            return ""

        if hasattr(payment.user, 'full_name') and payment.user.full_name:
            return payment.user.full_name

        first_name = getattr(payment.user, 'first_name', '')
        last_name = getattr(payment.user, 'last_name', '')

        if not first_name and not last_name and hasattr(payment.user, 'full_name'):
            return payment.user.full_name or ""

        full_name_parts = []
        if first_name and first_name != 'None':
            full_name_parts.append(first_name)
        if last_name and last_name != 'None':
            full_name_parts.append(last_name)

        full_name = " ".join(full_name_parts)

        return full_name

    @staticmethod
    def dehydrate_created_at(payment):
        if payment.created_at:
            local_time = timezone.localtime(payment.created_at)
            return local_time.strftime("%d.%m.%Y %H:%M")
        return ""

    @staticmethod
    def dehydrate_updated_at(payment):
        if payment.updated_at:
            local_time = timezone.localtime(payment.updated_at)
            return local_time.strftime("%d.%m.%Y %H:%M")
        return ""


    class Meta:
        model = Payment
        fields = (
            "payment_number",
            "amount",
            "status",
            "purpose",
            "user_email",
            "user_full_name",
            "payment_event_name",
            "organization_name",
            "payment_event_amount",
            "created_at",
            "updated_at",
        )
        export_order = (
            "payment_number",
            "amount",
            "status",
            "purpose",
            "user_email",
            "user_full_name",
            "payment_event_name",
            "organization_name",
            "payment_event_amount",
        )