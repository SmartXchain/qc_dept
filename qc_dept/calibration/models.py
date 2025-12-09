from datetime import timedelta

from django.db import models
from django.utils import timezone


class CalibrationSource(models.Model):
    """
    Represents an internal lab or external vendor that performs calibration.
    """
    name = models.CharField(max_length=255)
    contact_name = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    website = models.URLField(blank=True)
    is_iso_17025_accredited = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class CalibrationItem(models.Model):
    """
    A physical tool or instrument that requires periodic calibration.
    """

    STATUS_ACTIVE = "active"
    STATUS_DUE_SOON = "due_soon"
    STATUS_OVERDUE = "overdue"
    STATUS_OUT_OF_SERVICE = "out_of_service"
    STATUS_LOST = "lost"
    STATUS_SCRAPPED = "scrapped"

    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_DUE_SOON, "Due soon"),
        (STATUS_OVERDUE, "Overdue"),
        (STATUS_OUT_OF_SERVICE, "Out of service"),
        (STATUS_LOST, "Lost"),
        (STATUS_SCRAPPED, "Scrapped"),
    ]

    item_name = models.CharField(max_length=255)
    serial_number = models.CharField(
        max_length=255,
        blank=True,
        help_text="Unique identifier where available.",
    )
    department = models.CharField(max_length=255, blank=True)
    location = models.CharField(max_length=255, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
    )

    manufacturer = models.CharField(max_length=255, blank=True)
    model_number = models.CharField(max_length=255, blank=True)

    range_spec = models.CharField(
        max_length=255,
        blank=True,
        help_text="Measurement range, e.g. '0–1 in'.",
    )
    accuracy_spec = models.CharField(
        max_length=255,
        blank=True,
        help_text="Accuracy, e.g. '±0.001 in'.",
    )

    calibration_interval_days = models.PositiveIntegerField(
        default=365,
        help_text="Interval between calibrations in days.",
    )

    next_calibration_due = models.DateField(
        blank=True,
        null=True,
        help_text="Next calibration due date. Updated after each passed calibration.",
    )

    default_source = models.ForeignKey(
        CalibrationSource,
        on_delete=models.SET_NULL,
        related_name="items",
        blank=True,
        null=True,
        help_text="Typical lab/vendor used for this item.",
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["item_name", "serial_number"]

    def __str__(self) -> str:
        if self.serial_number:
            return f"{self.item_name} ({self.serial_number})"
        return self.item_name

    @property
    def is_overdue(self) -> bool:
        return bool(
            self.next_calibration_due
            and self.next_calibration_due < timezone.localdate()
        )

    @property
    def is_due_soon(self) -> bool:
        """
        Simple helper: due within 30 days.
        You can later make this configurable.
        """
        if not self.next_calibration_due:
            return False
        today = timezone.localdate()
        return today <= self.next_calibration_due <= today + timedelta(days=30)


class CalibrationRecord(models.Model):
    """
    A single calibration event for a CalibrationItem.
    Captures as-found/as-left condition and certificate details.
    """

    item = models.ForeignKey(
        CalibrationItem,
        on_delete=models.CASCADE,
        related_name="calibration_records",
    )

    date = models.DateField(
        default=timezone.localdate,
        help_text="Date calibration was performed.",
    )

    source = models.ForeignKey(
        CalibrationSource,
        on_delete=models.SET_NULL,
        related_name="calibration_records",
        blank=True,
        null=True,
        help_text="Lab or vendor that performed the calibration.",
    )

    technician = models.CharField(
        max_length=255,
        blank=True,
        help_text="Name or ID of the person performing calibration.",
    )

    as_found_passed = models.BooleanField(
        blank=True,
        null=True,
        help_text="As-found condition (pass/fail). Null if not recorded.",
    )
    as_left_passed = models.BooleanField(
        default=True,
        help_text="As-left condition (typically must be True for item to be used).",
    )

    as_found_condition = models.TextField(
        blank=True,
        help_text="Details of as-found condition, drift, or out-of-tolerance.",
    )
    as_left_condition = models.TextField(
        blank=True,
        help_text="Details of final condition after adjustment/repair.",
    )

    overall_passed = models.BooleanField(
        default=True,
        help_text="Final pass/fail disposition for this calibration event.",
    )

    certificate_number = models.CharField(
        max_length=255,
        blank=True,
        help_text="ID/number of the calibration certificate.",
    )

    certificate_file = models.FileField(
        upload_to="calibration/certificates/",
        blank=True,
        null=True,
        help_text="Upload the calibration certificate (PDF).",
    )

    comments = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self) -> str:
        return f"Calibration for {self.item} on {self.date}"

    def save(self, *args, **kwargs) -> None:
        """
        On save, if overall_passed is True, update the item's next_calibration_due
        based on its calibration_interval_days.
        """
        is_new = self.pk is None
        super().save(*args, **kwargs)

        item = self.item
        if self.overall_passed and item.calibration_interval_days:
            next_due = self.date + timedelta(days=item.calibration_interval_days)
            item.next_calibration_due = next_due
            item.save(update_fields=["next_calibration_due"])

