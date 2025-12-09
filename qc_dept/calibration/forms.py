# calibration/forms.py
from django import forms

from .models import CalibrationItem, CalibrationRecord, CalibrationSource


class CalibrationItemForm(forms.ModelForm):
    class Meta:
        model = CalibrationItem
        fields = [
            "item_name",
            "serial_number",
            "department",
            "location",
            "status",
            "manufacturer",
            "model_number",
            "range_spec",
            "accuracy_spec",
            "calibration_interval_days",
            "next_calibration_due",
            "default_source",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
            "next_calibration_due": forms.DateInput(attrs={"type": "date"}),
        }


class CalibrationRecordForm(forms.ModelForm):
    class Meta:
        model = CalibrationRecord
        fields = [
            "date",
            "source",
            "technician",
            "as_found_passed",
            "as_left_passed",
            "as_found_condition",
            "as_left_condition",
            "overall_passed",
            "certificate_number",
            "certificate_file",
            "comments",
        ]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "as_found_condition": forms.Textarea(attrs={"rows": 3}),
            "as_left_condition": forms.Textarea(attrs={"rows": 3}),
            "comments": forms.Textarea(attrs={"rows": 3}),
        }


class CalibrationSourceForm(forms.ModelForm):
    class Meta:
        model = CalibrationSource
        fields = [
            "name",
            "contact_name",
            "email",
            "phone",
            "website",
            "is_iso_17025_accredited",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

