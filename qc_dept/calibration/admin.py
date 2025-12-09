from django.contrib import admin

from .models import CalibrationItem, CalibrationRecord, CalibrationSource


class CalibrationRecordInline(admin.TabularInline):
    model = CalibrationRecord
    extra = 0
    fields = (
        "date",
        "source",
        "technician",
        "overall_passed",
        "certificate_number",
    )
    readonly_fields = ("created_at",)
    show_change_link = True


@admin.register(CalibrationItem)
class CalibrationItemAdmin(admin.ModelAdmin):
    list_display = (
        "item_name",
        "serial_number",
        "department",
        "location",
        "status",
        "next_calibration_due",
        "calibration_interval_days",
        "default_source",
    )
    list_filter = (
        "status",
        "department",
        "location",
        "default_source",
    )
    search_fields = (
        "item_name",
        "serial_number",
        "manufacturer",
        "model_number",
    )
    inlines = [CalibrationRecordInline]
    date_hierarchy = "next_calibration_due"
    ordering = ("item_name", "serial_number")


@admin.register(CalibrationSource)
class CalibrationSourceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "is_iso_17025_accredited",
        "website",
    )
    list_filter = ("is_iso_17025_accredited",)
    search_fields = ("name", "contact_name")


@admin.register(CalibrationRecord)
class CalibrationRecordAdmin(admin.ModelAdmin):
    list_display = (
        "item",
        "date",
        "source",
        "technician",
        "overall_passed",
        "certificate_number",
    )
    list_filter = (
        "overall_passed",
        "source",
        "date",
    )
    search_fields = (
        "item__item_name",
        "item__serial_number",
        "certificate_number",
        "technician",
    )
    date_hierarchy = "date"
    ordering = ("-date", "-created_at")

