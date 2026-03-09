from django.contrib import admin, messages
from django.shortcuts import redirect, render
from django.urls import path, reverse
from rangefilter.filters import DateRangeFilter
from safedelete.admin import SafeDeleteAdmin, highlight_deleted
from simple_history.admin import SimpleHistoryAdmin
from datetime import datetime
from server.apps.core.admin import ArchivedOnlyFilter
from server.apps.payments.forms import BankStatementUploadForm
from server.apps.payments.models import Payment, PaymentEvent
import qrcode
import base64
import io
from django.utils.html import format_html
from import_export.admin import ExportMixin
import re
from dataclasses import dataclass
from typing import Self
from django.contrib.admin import display
from server.apps.payments.resources import PaymentResource


@admin.register(PaymentEvent)
class PaymentEventAdmin(SafeDeleteAdmin):
    list_display = (highlight_deleted, "amount")
    list_filter = (ArchivedOnlyFilter, "organization")
    search_fields = ("organization__name",)
    autocomplete_fields = ("organization", "users", "sections")
    readonly_fields = (
        "public_qr_link",
        "created_at",
        "updated_at",
    )

    @admin.display(description="Публичная ссылка на QR")
    def public_qr_link(self, obj):
        if obj.pk:
            url = reverse("payment_public_qr_code", kwargs={"pk": obj.pk})
            return format_html(
                '<a href="{}" target="_blank">Открыть публичный QR</a><br><small style="color: #666;">{}</small>',
                url,
                url,
            )
        return "-"


@dataclass
class BankSection:
    DOCUMENT: str = "СекцияДокумент"
    END_DOCUMENT: str = "КонецДокумента"
    END_FILE: str = "КонецФайла"


@dataclass
class DocField:
    NUMBER: str = "Номер"
    DATE: str = "Дата"
    AMOUNT: str = "Сумма"
    DEBIT_DATE: str = "ДатаСписано"
    STATUS: str = "СтатусСоставителя"
    PURPOSE: str = "НазначениеПлатежа"


@admin.register(Payment)
class PaymentAdmin(SafeDeleteAdmin, SimpleHistoryAdmin, ExportMixin, admin.ModelAdmin):
    resource_class = PaymentResource

    list_display = (highlight_deleted, "payment_event_amount", "amount_colored", "status", "user")
    list_filter = (
        ArchivedOnlyFilter,
        ('created_at', DateRangeFilter),
        "status",
        "payment_event",
        "payment_event__organization",
        "user",
    )
    readonly_fields = (
        "user",
        "payer_name",
        "payment_event",
        "amount_colored",
        "purpose",
        "qr_code_image",
    )
    fields = (
        "users",
        "payer_name",
        "payment_event",
        "amount_colored",
        "status",
        "purpose",
        "qr_code_image",
    )
    autocomplete_fields = ("users", "payment_event",)
    list_select_related = ("payment_event", "payment_event__organization")
    change_list_template = "admin/payments/payment/change_list.html"

    def has_add_permission(self, request):
        return False

    @display(description="Сумма сбора", ordering="payment_event__amount")
    def payment_event_amount(self, obj: Payment):
        if obj.payment_event:
            return obj.payment_event.amount
        return "-"

    @display(description="Сумма платежа")
    def amount_colored(self, obj: Payment):
        if obj.is_overpaid:
            return format_html(
                '<span style="color:red;">{}</span>',
                obj.amount,
            )
        return obj.amount

    def get_urls(self):
        urlpatterns = [
            path(
                "upload-statement/",
                self.admin_site.admin_view(self.upload_statement),
                name="payment_upload_statement",
            ),
        ]
        return urlpatterns + super().get_urls()

    def upload_statement(self, request):
        if request.method == "POST":
            form = BankStatementUploadForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    content = self._read_file(request.FILES['statement_file'])
                    updated_count = self._process_bank_statement(content)
                    messages.success(request, f'Обновлено платежей: {updated_count}')
                    return redirect('admin:payments_payment_changelist')
                except UnicodeDecodeError as e:
                    messages.error(request, f'Ошибка декодирования файла: {e}')
                except Exception as e:
                    messages.error(request, f'Ошибка обработки файла: {e}')

        context = {
            **self.admin_site.each_context(request),
            "title": "Загрузка банковской выписки",
            "opts": self.model._meta,
            "form": BankStatementUploadForm(),
            "has_view_permission": self.has_view_permission(request),
        }
        return render(request, "admin/payments/payment/upload_bank_statement.html", context)

    @staticmethod
    def _read_file(file) -> str:
        content = file.read()

        for encoding in ['cp1251', 'utf-8', 'windows-1251']:
            try:
                return content.decode(encoding)
            except UnicodeDecodeError:
                continue
        try:
            return content.decode('cp1251', errors='ignore')
        except:
            return content.decode('utf-8', errors='ignore')

    @staticmethod
    def _parse_payment_details(purpose: str) -> int | None:
        purpose_lower = purpose.lower()
        payment_number = None

        if "№" in purpose_lower:
            match = re.search(r'№\s*(\d+)', purpose_lower)
            if match:
                payment_number = int(match.group(1))
        return payment_number

    def _process_bank_statement(self, content: str) -> int:
        docs = self.extract_documents(content)
        updated_count = 0

        for doc in docs:
            doc_purpose = doc.get("НазначениеПлатежа", "")
            payment_number = self._parse_payment_details(doc_purpose)

            amount = doc.get("Сумма", "")
            doc_date = doc.get("Дата", "")
            if payment_number and doc_date:
                payment_date = datetime.strptime(doc_date, '%d.%m.%Y').date()

                payments = Payment.objects.filter(
                    payment_number=payment_number,
                    amount=amount,
                    created_at__date=payment_date,
                    status="pending"
                )

                for payment in payments:
                    payment.status = "paid"
                    payment.save(update_fields=["status"])
                    updated_count += 1
        return updated_count

    @staticmethod
    def extract_documents(statement_text: str) -> list[dict[str, str]]:
        docs: list[dict[str, str]] = []
        current_doc: dict[str, str] = {}
        in_doc: bool = False
        doc_type: str = ""

        for line in statement_text.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith(f"{BankSection.DOCUMENT}="):
                in_doc, current_doc, doc_type = True, {}, line.split("=", 1)[1]
            elif in_doc and line in {BankSection.END_DOCUMENT, BankSection.END_FILE}:
                current_doc["doc_type"] = doc_type
                docs.append(current_doc)
                in_doc = False
            elif in_doc and "=" in line:
                key, value = line.split("=", 1)
                current_doc[key] = value
        return docs

    @staticmethod
    def determine_status(doc: dict[str, str]) -> str:
        paid_codes: set[str] = {"09"}
        failed_codes: set[str] = {"04", "07", "10"}

        code = doc.get(DocField.STATUS, "")

        if not doc.get(DocField.DEBIT_DATE):
            return "failed"
        if code in paid_codes:
            return "paid"
        if code in failed_codes:
            return "failed"

        return "pending"

    @display(description="QR-код")
    def qr_code_image(self: Self, obj: Payment) -> str:
        buffer = io.BytesIO()
        qrcode.make(obj.qr_code_data).save(buffer, format="PNG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return format_html(f'<img src="data:image/png;base64,{img_str}" style="width:200px;height:200px;" />')
