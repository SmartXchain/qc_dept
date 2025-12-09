# Calibration App – Design & Data Model

## 1. Overview

The **Calibration** app manages measurement and test equipment used in production and maintenance.  
It provides:

- A master list of calibrated items (gages, instruments, ovens, etc.).
- Full calibration history for each item.
- Tracking of calibration intervals, due dates, and status.
- Traceability to calibration sources (internal and external labs).
- Support for aerospace / Nadcap / AS9100 style audit requirements.

Core goals:

- Always know **what is due** and **what is overdue**.
- Maintain **traceable calibration history**.
- Capture **as-found / as-left** condition for impact assessment.
- Store and link **calibration certificates**.

---

## 2. Core Entities

### 2.1 CalibrationItem

Represents a physical piece of equipment or gage that requires calibration.

Key responsibilities:

- Identify the item (name, serial, model, etc.).
- Track where it is used (department / location).
- Store calibration interval and next due date.
- Store current status (active, overdue, out of service, etc.).
- Link to a default calibration source.

**Suggested fields**

| Field                    | Type              | Notes |
|--------------------------|-------------------|-------|
| `item_name`              | CharField         | Tool/equipment name. |
| `serial_number`          | CharField         | Unique identifier where available. |
| `department`             | CharField         | Owning or using department. |
| `location`               | CharField         | Physical storage/use location. |
| `status`                 | Choices           | Active, Due Soon, Overdue, Out of Service, Lost, Scrapped, etc. |
| `manufacturer`           | CharField         | Optional. |
| `model_number`           | CharField         | Optional. |
| `range_spec`             | CharField         | Measurement range, e.g. "0–1 in". |
| `accuracy_spec`          | CharField         | Accuracy, e.g. "±0.001 in". |
| `calibration_interval_days` | PositiveInteger | Interval between calibrations in days (e.g. 365). |
| `next_calibration_due`   | DateField         | Automatically updated after each passed calibration. |
| `default_source`         | FK to CalibrationSource | Normal vendor or internal lab used. |
| `notes`                  | TextField         | Free-form notes. |
| `created_at`             | DateTimeField     | Auto timestamp. |
| `updated_at`             | DateTimeField     | Auto timestamp. |

---

### 2.2 CalibrationSource

Represents an internal lab or external calibration vendor.

**Suggested fields**

| Field                        | Type          | Notes |
|------------------------------|---------------|-------|
| `name`                       | CharField     | Vendor / lab name. |
| `contact_name`               | CharField     | Optional. |
| `email`                      | EmailField    | Optional. |
| `phone`                      | CharField     | Optional. |
| `website`                    | URLField      | Optional. |
| `is_iso_17025_accredited`    | BooleanField  | For audit questions. |
| `notes`                      | TextField     | Notes, scope info, etc. |
| `created_at` / `updated_at`  | DateTimeField | Auto timestamps. |

---

### 2.3 CalibrationRecord

Represents a single calibration event for a given item.

Key responsibilities:

- Store date, technician, and source.
- Capture as-found and as-left condition.
- Track pass/fail and any comments.
- Link to a certificate (number and file).
- Update the item’s next calibration due date.

**Suggested fields**

| Field                 | Type            | Notes |
|-----------------------|-----------------|-------|
| `item`                | FK to CalibrationItem | The item being calibrated. |
| `date`                | DateField       | Date of calibration (default: today). |
| `source`              | FK to CalibrationSource | Where calibration was performed (can override default). |
| `technician`          | CharField       | Name or ID of person performing calibration. |
| `as_found_passed`     | NullBoolean     | As-found result (pass/fail/unknown). |
| `as_left_passed`      | BooleanField    | As-left condition (usually must be True for use). |
| `as_found_condition`  | TextField       | Notes about as-found deviation, drift, etc. |
| `as_left_condition`   | TextField       | Notes about final condition after adjustment. |
| `overall_passed`      | BooleanField    | Final disposition of the calibration event. |
| `certificate_number`  | CharField       | Vendor or internal certificate ID. |
| `certificate_file`    | FileField       | Uploaded certificate PDF. |
| `comments`            | TextField       | Additional notes / actions taken. |
| `created_at`          | DateTimeField   | Auto timestamp. |

**Business rule**

- When a `CalibrationRecord` with `overall_passed=True` is saved, the related `CalibrationItem.next_calibration_due` is automatically set to:

> `record.date + item.calibration_interval_days`

---

## 3. Status & Due Date Logic

`CalibrationItem.status` should be driven by `next_calibration_due` and simple rules:

- **Active**: not due soon, not overdue.
- **Due Soon**: due within configurable window (e.g. 30 days).
- **Overdue**: `next_calibration_due` < today.
- **Out of Service**: manually set; excludes item from use.
- **Lost / Scrapped**: manually set; excluded from dashboards.

(Implementation detail: the status may be manually managed initially; later you can add scheduled tasks to auto-update based on due dates.)

---

## 4. As-Found / As-Left & Impact

For aerospace / Nadcap environments:

- **As Found**: condition before any adjustments.
  - Used to determine if the item was out of tolerance and whether prior work may be affected.
- **As Left**: condition after calibration and any adjustments.

Out-of-tolerance events can trigger:

- Impact assessment (not modeled yet, but supported by text fields and flags).
- Additional workflow or a separate “Nonconformance” app later.

---

## 5. Dashboards & Reporting (future UX)

Not part of the data model, but this app supports:

- Lists of items by status:
  - Due in 30 days.
  - Overdue.
  - Out of service.
- Filters by:
  - Department.
  - Location.
  - Calibration source.
- Exports and printouts:
  - Calibration due list.
  - Full calibration history for an item.
  - Vendor/calibration source list.

---

## 6. Database Schema (High Level)

- One **CalibrationSource** can be linked to many **CalibrationItem** (as default) and many **CalibrationRecord**.
- One **CalibrationItem** has many **CalibrationRecord**.

See the ER diagram section below for a visual representation.

