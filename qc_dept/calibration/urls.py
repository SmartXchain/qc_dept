# calibration/urls.py
from django.urls import path

from . import views

app_name = "calibration"

urlpatterns = [
    # Calibration Items
    path("items/", views.CalibrationItemListView.as_view(), name="item_list"),
    path("items/add/", views.CalibrationItemCreateView.as_view(), name="item_add"),
    path("items/<int:pk>/", views.CalibrationItemDetailView.as_view(), name="item_detail"),
    path("items/<int:pk>/edit/", views.CalibrationItemUpdateView.as_view(), name="item_edit"),

    # Calibration Records (created from item detail usually)
    path(
        "items/<int:item_pk>/records/add/",
        views.CalibrationRecordCreateView.as_view(),
        name="record_add",
    ),
    path(
        "records/<int:pk>/edit/",
        views.CalibrationRecordUpdateView.as_view(),
        name="record_edit",
    ),

    # Sources
    path("sources/", views.CalibrationSourceListView.as_view(), name="source_list"),
    path("sources/add/", views.CalibrationSourceCreateView.as_view(), name="source_add"),
    path("sources/<int:pk>/edit/", views.CalibrationSourceUpdateView.as_view(), name="source_edit"),

    # PDF printout for a single item + history
    path(
        "items/<int:pk>/pdf/",
        views.calibration_item_pdf_view,
        name="item_pdf",
    ),
    path("dashboard/", views.CalibrationDashboardView.as_view(), name="dashboard"),
    path("departments/", views.DepartmentBrowseView.as_view(), name="department_browse"),
    path(
        "reports/due-this-month.pdf",
        views.due_this_month_pdf_view,
        name="due_this_month_pdf",
    ),
]

