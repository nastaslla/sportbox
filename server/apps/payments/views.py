import logging
import re
from decimal import Decimal
import base64
import io
from typing import cast
from uuid import UUID

import qrcode
from bs4 import BeautifulSoup
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.utils.datetime_safe import date, datetime
from django.views import View
from sequences import get_next_value

from server.apps.core.views import RoleRequiredMixin
from server.apps.payments.forms import PaymentEventSearchForm, PaymentSearchForm, PaymentEventForm, BankStatementUploadForm, PublicPaymentForm, \
    PaymentForm
from server.apps.payments.models import Payment, PaymentEvent

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, FormView

from django.http import HttpRequest, HttpResponse

from server.apps.users.models import User

logger = logging.getLogger(__name__)


class ModeratorPaymentUploadView(RoleRequiredMixin, FormView):
    template_name = "page/payment/modal_form_extract/file.html"
    form_class = BankStatementUploadForm
    success_url = reverse_lazy("payment_list_moderator")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payment_events_background_html'] = self.request.session.get('payment_events_background_html', '')
        return context

    def form_valid(self, form):
        file = form.cleaned_data['statement_file']
        try:
            content = self._read_file(file)
            updated_count = self._process_bank_statement(content)
            print(f"Обновлено платежей: {updated_count}")
        except UnicodeDecodeError as e:
            print(f"Ошибка декодирования файла: {e}")
        except Exception as e:
            print(f"Ошибка обработки файла: {e}")

        return super().form_valid(form)

    @staticmethod
    def _read_file(file) -> str:
        content = file.read()
        for encoding in ['cp1251', 'utf-8', 'windows-1251']:
            try:
                return content.decode(encoding)
            except UnicodeDecodeError:
                continue
        return content.decode('cp1251', errors='ignore')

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
            if line.startswith("DOCUMENT="):
                in_doc, current_doc, doc_type = True, {}, line.split("=", 1)[1]
            elif in_doc and line in {"ENDDOCUMENT", "ENDFILE"}:
                current_doc["doc_type"] = doc_type
                docs.append(current_doc)
                in_doc = False
            elif in_doc and "=" in line:
                key, value = line.split("=", 1)
                current_doc[key] = value
        return docs


class ModeratorPaymentEventAddView(LoginRequiredMixin, RoleRequiredMixin, CreateView, ):
    template_name = "page/payment_event/modal_form/create.html"
    form_class = PaymentEventForm
    success_url = reverse_lazy("payment_event_list_moderator")
    model = PaymentEvent

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payment_events_background_html'] = self.request.session.get('payment_events_background_html', '')
        return context


class ModeratorPaymentEventEditView(LoginRequiredMixin, RoleRequiredMixin, UpdateView, ):
    template_name = "page/payment_event/modal_form/edit.html"
    form_class = PaymentEventForm
    success_url = reverse_lazy("payment_event_list_moderator")
    model = PaymentEvent

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payment_events_background_html'] = self.request.session.get('payment_events_background_html', '')
        return context


class ModeratorPaymentEditView(LoginRequiredMixin, RoleRequiredMixin, UpdateView, ):
    template_name = "page/payment/modal_form/edit.html"
    form_class = PaymentForm
    success_url = reverse_lazy("payment_list_moderator")
    model = Payment

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payments_background_html'] = self.request.session.get('payments_background_html', '')
        return context


class ModeratorPaymentListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = Payment
    template_name = "page/payment/index.html"
    context_object_name = "payments"
    paginate_by = 20
    form_class = PaymentSearchForm

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)

        full_html = render_to_string(
            self.template_name,
            self.get_context_data(),
            request=request
        )

        background_html = self._extract_background_content(full_html)

        request.session['payments_background_html'] = background_html
        request.session.modified = True

        return response

    @staticmethod
    def _extract_background_content(full_html):
        try:
            soup = BeautifulSoup(full_html, features="html.parser")

            users_block = soup.find('div', class_='page')
            if users_block:
                return str(users_block)
        except ImportError:
            pass
        return full_html

    def get_queryset(self):
        queryset = Payment.objects.all().order_by('amount')

        user = self.request.user

        if user.role == "trainer":
            queryset = queryset.filter(user__coach=user)

        form = self.form_class(self.request.GET)

        if form.is_valid():
            return self._apply_filters(queryset, form.cleaned_data)
        return queryset

    @staticmethod
    def _apply_filters(queryset, cleaned_data):
        filter_mapping = {
            'full_name': 'user__full_name__icontains',
            'purpose': 'purpose__icontains',
            'amount': 'amount__icontains',
            'status': 'status',
        }

        filters = {}
        for field, lookup in filter_mapping.items():
            value = cleaned_data.get(field)
            if value and value != 'none':
                filters[lookup] = value

        return queryset.filter(**filters) if filters else queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = self.form_class(self.request.GET)
        context['page_range'] = self._get_page_range(context)
        return context

    @staticmethod
    def _get_page_range(context):
        paginator = context['paginator']
        page_obj = context['page_obj']
        current_page = page_obj.number
        total_pages = paginator.num_pages

        if total_pages <= 5:
            return list(range(1, total_pages + 1))

        ranges = {
            (1, 2): [1, 2, 3, '...', total_pages],
            (total_pages - 1, total_pages): [total_pages - 3, total_pages - 2, total_pages - 1, total_pages],
        }

        for (start, end), page_range in ranges.items():
            if start <= current_page <= end:
                return page_range

        return [current_page - 1, current_page, current_page + 1, '...', total_pages]


class ModeratorPaymentEventListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = PaymentEvent
    template_name = "page/payment_event/index.html"
    context_object_name = "payment_events"
    paginate_by = 20
    form_class = PaymentEventSearchForm

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)

        full_html = render_to_string(
            self.template_name,
            self.get_context_data(),
            request=request
        )

        background_html = self._extract_background_content(full_html)

        request.session['payment_events_background_html'] = background_html
        request.session.modified = True

        return response

    @staticmethod
    def _extract_background_content(full_html):
        try:
            soup = BeautifulSoup(full_html, features="html.parser")

            users_block = soup.find('div', class_='page')
            if users_block:
                return str(users_block)
        except ImportError:
            pass
        return full_html

    def get_queryset(self):
        queryset = PaymentEvent.objects.all().order_by('amount')

        form = self.form_class(self.request.GET)

        if form.is_valid():
            return self._apply_filters(queryset, form.cleaned_data)
        return queryset

    @staticmethod
    def _apply_filters(queryset, cleaned_data):
        filter_mapping = {
            'description': 'description__icontains',
            'mandatory_for': 'mandatory_for',
            'amount': 'amount__icontains',
        }

        filters = {}
        for field, lookup in filter_mapping.items():
            value = cleaned_data.get(field)
            if value and value != 'none':
                filters[lookup] = value

        return queryset.filter(**filters) if filters else queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = self.form_class(self.request.GET)
        context['page_range'] = self._get_page_range(context)
        return context

    @staticmethod
    def _get_page_range(context):
        paginator = context['paginator']
        page_obj = context['page_obj']
        current_page = page_obj.number
        total_pages = paginator.num_pages

        if total_pages <= 5:
            return list(range(1, total_pages + 1))

        ranges = {
            (1, 2): [1, 2, 3, '...', total_pages],
            (total_pages - 1, total_pages): [total_pages - 3, total_pages - 2, total_pages - 1, total_pages],
        }

        for (start, end), page_range in ranges.items():
            if start <= current_page <= end:
                return page_range

        return [current_page - 1, current_page, current_page + 1, '...', total_pages]


class PaymentListView(LoginRequiredMixin, ListView):
    model = Payment
    ordering = "-created_at"
    context_object_name = "payments"
    template_name = "page/profile/payment/index.html"

    def get_queryset(self):
        queryset = super().get_queryset().filter(user=self.request.user)
        queryset = queryset.select_related("payment_event", "payment_event__organization")
        return queryset


class UserPaymentListView(LoginRequiredMixin, ListView):
    model = Payment
    ordering = "-created_at"
    context_object_name = "payments"
    template_name = "page/users/profile/payment/index.html"

    def get_target_user(self):
        pk = self.kwargs.get('pk')
        return get_object_or_404(User, pk=pk)

    def get_queryset(self):
        user = self.get_target_user()
        queryset = super().get_queryset().filter(user=user)
        queryset = queryset.select_related("payment_event", "payment_event__organization")
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_user'] = self.get_target_user()
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context


class PaymentEventListView(LoginRequiredMixin, ListView):
    model = PaymentEvent
    template_name = "page/profile/payment_event/index.html"
    context_object_name = "events"
    ordering = "-created_at"

    def get_queryset(self):
        user = cast(User, self.request.user)
        qs = super().get_queryset()

        conditions = [
            Q(users=user),
            Q(sections__students__student=user)
        ]

        if user.role == "sportsman":
            conditions.append(Q(mandatory_for__in=["athlete", "both"]) & Q(mandatory_for__isnull=False))
        elif user.role == "trainer":
            conditions.append(Q(mandatory_for__in=["coach", "both"]) & Q(mandatory_for__isnull=False))
        elif user.role == "sponsor":
            conditions.append(Q(mandatory_for="sponsor") & Q(mandatory_for__isnull=False))

        combined_query = Q()
        for condition in conditions:
            combined_query |= condition

        qs = qs.filter(combined_query).distinct()

        return qs.select_related("organization").prefetch_related("sections", "users")


class QRCode:
    @staticmethod
    def generate_payment_purpose(payment_number: int, event: PaymentEvent, amount: Decimal) -> str:
        today = date.today().strftime("%d.%m.%Y")
        base_purpose = (getattr(event, "description", None) or "Пожертвование")
        return f"{base_purpose} №{payment_number} от {today}. Сумма {amount}."

    @staticmethod
    def create_image(qr_data: str) -> str:
        qr_image = qrcode.make(qr_data)
        buf = io.BytesIO()
        qr_image.save(buf, format="PNG")
        return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('utf-8')}"

    @staticmethod
    def generate_qr_code_data(event: PaymentEvent, purpose: str, amount: Decimal) -> str:
        org = event.organization
        required_fields = [
            "ST00012",
            f"Purpose={purpose}",
            f"Sum={int(amount * 100)}",
            f"Name={org.name}",
            f"PersonalAcc={org.personal_account}",
            f"BankName={org.bank_name}",
            f"CorrespAcc={org.correspondent_account}",
            f"BIC={org.bik}",
            f"PayeeINN={org.inn}",
            f"KPP={org.kpp}",
        ]
        optional_fields = [f"UIN={org.uin}" if org.uin else None]
        return "|".join(required_fields + [f for f in optional_fields if f])

    def get_or_create_payment(self, event: PaymentEvent, request: HttpRequest, user: User | None = None, amount: Decimal | None = None) -> Payment:
        session_key = None if user else self.get_anonymous_session_key(request)

        if amount is None:
            amount = event.amount

        existing_payment = self._get_existing_payment(event, user, session_key, amount)
        if existing_payment:
            return existing_payment

        self._delete_existing_payments_with_different_amount(event, user, session_key, amount)

        return self._create_new_payment(event, user, session_key, amount)

    @staticmethod
    def _get_existing_payment(event: PaymentEvent, user: User | None, session_key: str | None, amount: Decimal) -> Payment | None:
        qs = Payment.objects.filter(
            payment_event=event,
            status="pending",
            amount=amount
        )
        if user:
            qs = qs.filter(user=user)
        elif session_key:
            qs = qs.filter(session_key=session_key)
        return qs.first()

    @staticmethod
    def _delete_existing_payments_with_different_amount(event: PaymentEvent, user: User | None, session_key: str | None, amount: Decimal):
        qs = Payment.objects.filter(
            payment_event=event,
            status="pending"
        ).exclude(amount=amount)

        if user:
            qs = qs.filter(user=user)
        elif session_key:
            qs = qs.filter(session_key=session_key)

        qs.delete()

    def _create_new_payment(self, event: PaymentEvent, user: User | None, session_key: str | None, amount: Decimal) -> Payment:
        payment_number = get_next_value("payment_number")
        purpose = self.generate_payment_purpose(payment_number, event, amount)
        qr_code = self.generate_qr_code_data(event=event, purpose=purpose, amount=amount)

        return Payment.objects.create(
            user=user,
            session_key=session_key,
            payment_event=event,
            payment_number=payment_number,
            amount=amount,
            purpose=purpose,
            status="pending",
            qr_code_data=qr_code,
        )

    @staticmethod
    def get_anonymous_session_key(request: HttpRequest) -> str:
        if not request.session.session_key:
            request.session.save()
        return request.session.session_key


class PublicPaymentEventQRCodeView(QRCode, View):
    template_name = "public/qr_code.html"
    form = PublicPaymentForm

    def get(self, request: HttpRequest, pk: UUID) -> HttpResponse:
        event = get_object_or_404(PaymentEvent, pk=pk)
        user = request.user if request.user.is_authenticated else None

        amount = event.amount
        payer_name = user.full_name if user else None

        form = self.form(initial={'amount': amount})

        if request.GET:
            form = self.form(request.GET)
            if form.is_valid():
                amount = form.cleaned_data["amount"]
                payer_name = payer_name or form.cleaned_data.get("payer_name")

        payment = self.get_or_create_payment(event, request, user, amount)

        if payer_name:
            payment.payer_name = payer_name

        payment.save()

        qr_image = self.create_image(payment.qr_code_data)

        return render(request, self.template_name, {
            "qr_image": qr_image,
            "payment": payment,
            "event": event,
            "form": form,
            "current_amount": amount,
        })
