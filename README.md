<p align="center"><img src="verification-client/assets/logo.png" alt="Smart Liquor Shop original logo" width="240"></p>

# Smart Liquor Shop — Retail POS, AI Verification and IoT

![Java](https://img.shields.io/badge/Java-ED8B00?logo=openjdk) ![JavaFX](https://img.shields.io/badge/JavaFX-555555) ![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-000000?logo=flask) ![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white) ![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv) ![YOLO](https://img.shields.io/badge/YOLO11-Ultralytics-111827) ![Raspberry Pi](https://img.shields.io/badge/Raspberry%20Pi-A22846?logo=raspberrypi) ![Postman](https://img.shields.io/badge/Postman-FF6C37?logo=postman)

An integrated retail solution combining a JavaFX point-of-sale application with a Python-based purchase verification prototype, REST services, computer vision and IoT gate control.

## Project Purpose

Smart Liquor Shop aims to reduce unauthorized product removal and improve the traceability of purchased bottles at retail checkout or exit points. It connects sales records with individual bottle-cap tags, guides customers or operators through verification, and aims to permit exit only after the purchased items have been processed. Computer vision assists the one-bottle-at-a-time workflow. The project demonstrates the integration of desktop software, REST services, relational data, edge AI and IoT hardware; it is not a certified security or safety system.

The POS component supports retail staff with billing, product and stock management, purchasing, suppliers, bottle-cap registration, orders, finance, reports and user management. The verification component uses sales and tag records to support controlled product release.

## Main capabilities

- JavaFX POS: billing, inventory, purchasing, suppliers, orders, bottle-cap registration, finance, reporting and user management.

- Bill lookup and item-level verification progress.
- Bottle-cap barcode/tag input, validation against registered products and bill items, and duplicate-use checks.
- Transactional tag assignment, item quantity tracking and bottle-cap allocation updates.
- Live camera preview with Ultralytics YOLO11n bottle detection and multiple-bottle UI blocking.
- Raspberry Pi GPIO relay control and LCD status messages, with desktop webcam and non-GPIO development paths.
- Gate-control workflow after all bill items are reported processed.
- Postman collection for API exploration.

## Architecture

```mermaid
flowchart LR
  STAFF[Retail staff] --> POS[JavaFX POS]
  POS --> DB
  U[Customer or operator] --> C[Tkinter client]
  CAM[Camera] --> CV[OpenCV and YOLO11n]
  CV --> C
  SC[Barcode input] --> C
  C -->|REST JSON| API[Flask bill and scan APIs]
  API --> DB[(MySQL)]
  C --> LCD[LCD status]
  C --> GPIO[GPIO relay and gate]
```

## Verification workflow

1. Retrieve a purchase bill and display item status.
2. Start the camera-assisted verification session and scan a bottle-cap tag.
3. Validate tag availability and product association with the bill.
4. Assign the tag in the backend and update item completion and allocation records.
5. Refresh the bill; the client requests gate activation when all items are reported processed.

The vision component detects bottles, not unique product identities. The current UI interlock and gate workflow require independent safety and security validation.

## REST API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/bills/{bill_no} | Retrieve bill details |
| POST | /api/bills/scan/validate | Validate a tag against a bill |
| POST | /api/bills/scan/assign | Assign a tag and update sales records |

Scan requests use JSON fields billNo and tagId. See the included Postman collection for request examples; use development-only data.

## Repository structure

| Path | Responsibility |
|---|---|
| verification-client/ | Python Tkinter client, camera inference, API integration and hardware services |
| backend-server/ | Flask application factory, bill and scan routes, SQLAlchemy integration and transactional database services |
| postman/ | API collection and reference screenshots |
| database/smart_liquor_shop1.sql | Database script; review before importing |
| pos-client/ | JavaFX POS source, resources and original Ant build files |
| legacy/root-build/ | Preserved historical root build files; not the active POS build |
| docs/ | Product architecture and documentation |

## Technology stack

- POS: Java, JavaFX, JDBC, JasperReports and Ant.

- Client: Python, Tkinter, Pillow, Requests.
- Computer vision: OpenCV, Ultralytics, bundled YOLO11n weights; Picamera2 or webcam.
- Edge hardware: Raspberry Pi GPIO, relay and LCD services.
- Server: Flask >=3.0.0, Flask-SQLAlchemy >=3.1.1, python-dotenv >=1.0.1, mysql-connector-python >=8.0.0.
- Database: MySQL.

## Local development

Use isolated development environments and a reviewed, sanitized database. Do not connect a live gate or production database during initial testing.

### POS client

Open pos-client/ in a compatible JavaFX development environment. The original Ant build references NetBeans metadata not present in the tracked directory; restore that metadata or migrate the build before compiling. Review local database configuration and bundled dependencies. Run from the component directory to preserve relative resource paths.

### Backend

```bash
cd backend-server
python -m venv .venv
# Activate the virtual environment for your OS.
python -m pip install -r requirements.txt
python run.py
```

Configure DB_USER, DB_PASSWORD, DB_HOST and DB_NAME in a private local environment file. The development entry point uses port 5000 and debug mode; do not expose it to untrusted networks.

### Client

```bash
cd verification-client
python -m venv .venv
# Activate the virtual environment for your OS.
python -m pip install -r requirements.txt
python app.py
```

Configure the client API base URL for your development server. Tkinter and Raspberry Pi-specific camera/GPIO/LCD packages may require OS-level installation. Use a webcam or simulated hardware for development. The optional start.py script installs dependencies and checks API connectivity.

## Security, safety and current status

Research prototype; no end-to-end build, hardware test, model benchmark or security assessment was performed for this README update. Before deployment, review API authentication and authorization, transaction concurrency and idempotency, fail-closed behavior on camera or network failure, hardware interlocks and emergency egress, dependency and model licensing, and logging. Remove secrets from version control and rotate any exposed credentials. The current server logs its database connection URI and runs with debug enabled in its development entry point; these require correction before deployment. Generated Python caches and local IDE files should not be tracked.

The POS and verification clients are separate components. Their shared database integration is intended by the source structure and SQL services; end-to-end interoperability has not been tested.
