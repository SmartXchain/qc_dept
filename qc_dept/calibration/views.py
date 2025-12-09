# calibration/views.py
# imports
from django.shortcuts import get_object_or_404, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
)
from django.http import HttpResponse
from django.template.loader import render_to_string
from weasyprint import HTML

from .models import CalibrationItem, CalibrationRecord, CalibrationSource
from .forms import (
    CalibrationItemForm,
    CalibrationRecordForm,
    CalibrationSourceForm,
)
import json
import calendar

from django.db.models import Count, Q
from django.utils import timezone
from django.views.generic import TemplateView

# item views
class CalibrationItemListView(ListView):
    model = CalibrationItem
    template_name = "calibration/item_list.html"
    context_object_name = "items"
    paginate_by = 25

    def get_queryset(self):
        qs = super().get_queryset().select_related("default_source")
        q = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()
        department = self.request.GET.get("department", "").strip()

        if q:
            qs = qs.filter(
                Q(item_name__icontains=q) | Q(serial_number__icontains=q)
            )
        if status:
            qs = qs.filter(status=status)
        if department:
            qs = qs.filter(department=department)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # For filters + browse-by-department
        context["selected_department"] = self.request.GET.get("department", "").strip()
        context["selected_status"] = self.request.GET.get("status", "").strip()
        context["search_query"] = self.request.GET.get("q", "").strip()
        return context


class CalibrationItemDetailView(DetailView):
    model = CalibrationItem
    template_name = "calibration/item_detail.html"
    context_object_name = "item"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["records"] = (
            self.object.calibration_records.select_related("source")
        )
        return context

class CalibrationItemCreateView(CreateView):
    model = CalibrationItem
    form_class = CalibrationItemForm
    template_name = "calibration/item_form.html"

    def get_success_url(self):
        return reverse("calibration:item_detail", args=[self.object.pk])


class CalibrationItemUpdateView(UpdateView):
    model = CalibrationItem
    form_class = CalibrationItemForm
    template_name = "calibration/item_form.html"

    def get_success_url(self):
        return reverse("calibration:item_detail", args=[self.object.pk])

# record views
class CalibrationRecordCreateView(CreateView):
    model = CalibrationRecord
    form_class = CalibrationRecordForm
    template_name = "calibration/record_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.item = get_object_or_404(CalibrationItem, pk=kwargs["item_pk"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.item = self.item
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["item"] = self.item
        return context

    def get_success_url(self):
        return reverse("calibration:item_detail", args=[self.item.pk])


class CalibrationRecordUpdateView(UpdateView):
    model = CalibrationRecord
    form_class = CalibrationRecordForm
    template_name = "calibration/record_form.html"

    def get_success_url(self):
        return reverse("calibration:item_detail", args=[self.object.item.pk])


# source views
class CalibrationSourceListView(ListView):
    model = CalibrationSource
    template_name = "calibration/source_list.html"
    context_object_name = "sources"
    paginate_by = 25


class CalibrationSourceCreateView(CreateView):
    model = CalibrationSource
    form_class = CalibrationSourceForm
    template_name = "calibration/source_form.html"
    success_url = reverse_lazy("calibration:source_list")


class CalibrationSourceUpdateView(UpdateView):
    model = CalibrationSource
    form_class = CalibrationSourceForm
    template_name = "calibration/source_form.html"
    success_url = reverse_lazy("calibration:source_list")

# pdf printout
# calibration/views.py (continued)

def calibration_item_pdf_view(request, pk):
    item = get_object_or_404(CalibrationItem, pk=pk)
    records = item.calibration_records.select_related("source")

    html_string = render_to_string(
        "calibration/item_pdf.html",
        {
            "item": item,
            "records": records,
            "request": request,  # if you need absolute URLs for static
        },
    )

    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    pdf_bytes = html.write_pdf()

    filename = f"Calibration_{item.item_name}_{item.serial_number or item.pk}.pdf"
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="{filename}"'
    return response

# Dashboard
class CalibrationDashboardView(TemplateView):
    template_name = "calibration/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        items = CalibrationItem.objects.all()

        total_items = items.count()
        count_active = items.filter(status=CalibrationItem.STATUS_ACTIVE).count()
        count_due_soon = items.filter(status=CalibrationItem.STATUS_DUE_SOON).count()
        count_overdue = items.filter(status=CalibrationItem.STATUS_OVERDUE).count()
        count_oos = items.filter(status=CalibrationItem.STATUS_OUT_OF_SERVICE).count()

        context.update(
            {
                "total_items": total_items,
                "count_active": count_active,
                "count_due_soon": count_due_soon,
                "count_overdue": count_overdue,
                "count_out_of_service": count_oos,
            }
        )

        # Department breakdown
        dept_stats = (
            items.values("department")
            .annotate(
                total=Count("id"),
                active=Count(
                    "id", filter=Q(status=CalibrationItem.STATUS_ACTIVE)
                ),
                due_soon=Count(
                    "id", filter=Q(status=CalibrationItem.STATUS_DUE_SOON)
                ),
                overdue=Count(
                    "id", filter=Q(status=CalibrationItem.STATUS_OVERDUE)
                ),
            )
            .order_by("department")
        )

        dept_labels = []
        dept_active = []
        dept_due_soon = []
        dept_overdue = []

        for row in dept_stats:
            label = row["department"] or "Unassigned"
            dept_labels.append(label)
            dept_active.append(row["active"])
            dept_due_soon.append(row["due_soon"])
            dept_overdue.append(row["overdue"])

        # Serialize chart data as JSON-safe strings
        context["chart_dept_labels"] = json.dumps(dept_labels)
        context["chart_dept_active"] = json.dumps(dept_active)
        context["chart_dept_due_soon"] = json.dumps(dept_due_soon)
        context["chart_dept_overdue"] = json.dumps(dept_overdue)

        # Status pie chart
        context["chart_status_labels"] = json.dumps(
            ["Active", "Due soon", "Overdue", "Out of service"]
        )
        context["chart_status_values"] = json.dumps(
            [count_active, count_due_soon, count_overdue, count_oos]
        )

        # Quick list of overdue & due soon for table
        context["overdue_items"] = items.filter(
            status=CalibrationItem.STATUS_OVERDUE
        ).select_related("default_source")[:50]
        context["due_soon_items"] = items.filter(
            status=CalibrationItem.STATUS_DUE_SOON
        ).select_related("default_source")[:50]

        return context

class DepartmentBrowseView(TemplateView):
    template_name = "calibration/department_browse.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        items = CalibrationItem.objects.all()
        dept_stats = (
            items.values("department")
            .annotate(
                total=Count("id"),
                overdue=Count(
                    "id", filter=Q(status=CalibrationItem.STATUS_OVERDUE)
                ),
                due_soon=Count(
                    "id", filter=Q(status=CalibrationItem.STATUS_DUE_SOON)
                ),
            )
            .order_by("department")
        )

        # Decorate with a friendly label
        departments = []
        for row in dept_stats:
            label = row["department"] or "Unassigned"
            departments.append(
                {
                    "name": row["department"] or "",
                    "label": label,
                    "total": row["total"],
                    "overdue": row["overdue"],
                    "due_soon": row["due_soon"],
                }
            )

        context["departments"] = departments
        return context

def due_this_month_pdf_view(request):
    today = timezone.localdate()
    first_day = today.replace(day=1)
    last_day_num = calendar.monthrange(today.year, today.month)[1]
    last_day = today.replace(day=last_day_num)

    items = CalibrationItem.objects.filter(
        next_calibration_due__gte=first_day,
        next_calibration_due__lte=last_day,
    ).select_related("default_source")

    html_string = render_to_string(
        "calibration/due_this_month_pdf.html",
        {
            "items": items,
            "month": today.strftime("%B %Y"),
            "generated_on": today,
            "request": request,
        },
    )

    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    pdf_bytes = html.write_pdf()

    filename = f"Calibration_Due_{today.strftime('%Y_%m')}.pdf"
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename=\"{filename}\"'
    return response

