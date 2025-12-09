erDiagram
    CALIBRATIONSOURCE ||--o{ CALIBRATIONITEM : "default_source"
    CALIBRATIONSOURCE ||--o{ CALIBRATIONRECORD : "performed_by"
    CALIBRATIONITEM ||--o{ CALIBRATIONRECORD : "has records"

    CALIBRATIONSOURCE {
        int id PK
        string name
        string contact_name
        string email
        string phone
        string website
        bool is_iso_17025_accredited
        datetime created_at
        datetime updated_at
    }

    CALIBRATIONITEM {
        int id PK
        string item_name
        string serial_number
        string department
        string location
        string status
        string manufacturer
        string model_number
        string range_spec
        string accuracy_spec
        int calibration_interval_days
        date next_calibration_due
        int default_source_id FK
        text notes
        datetime created_at
        datetime updated_at
    }

    CALIBRATIONRECORD {
        int id PK
        int item_id FK
        int source_id FK
        date date
        string technician
        bool as_found_passed
        bool as_left_passed
        text as_found_condition
        text as_left_condition
        bool overall_passed
        string certificate_number
        string certificate_file
        text comments
        datetime created_at
    }

