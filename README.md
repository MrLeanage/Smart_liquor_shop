<p align="center"><img src="src/lib/img/logo.png" alt="Smart Liquor Shop original logo" width="220"></p>

# Smart Liquor Shop — Desktop POS

![Java](https://img.shields.io/badge/Java-ED8B00?logo=openjdk) ![JavaFX](https://img.shields.io/badge/JavaFX-555555) ![JDBC](https://img.shields.io/badge/JDBC-555555) ![Ant](https://img.shields.io/badge/Ant-A81C7D?logo=apacheant)

JavaFX desktop point-of-sale and retail management application for liquor-shop operations.

## Project Purpose

Help liquor retailers manage day-to-day point-of-sale operations, inventory, purchasing, suppliers, bottle-cap records and reporting in a single desktop application, reducing fragmented manual record keeping.

## Modules

| Module | Source evidence |
|---|---|
| Billing and sales | BillingServices, SalesItem |
| Inventory | ItemStockServices, ProductServices, ItemWithdraw |
| Purchasing | PurchaseServices, Purchase |
| Suppliers | SupplierServices, ProductSupplierPopUPServices |
| Bottle cap records | BottleCapServices, BottleCapRegisterServices |
| Orders | OrderServices, OrderMenuServices |
| Finance and reports | FinanceManagement, JRXMLReports |
| Users and notifications | UserManagement, NotificationManagement |

## Architecture

```mermaid
flowchart TD
  V[JavaFX views] --> S[Java service classes]
  S --> M[Domain models]
  S --> U[JDBC and query utilities]
  U --> D[SQL database]
  V --> R[JasperReports resources]
```

## Repository structure

- src/view — desktop interface modules and report resources.
- src/service — business services.
- src/model — domain models.
- src/util — database, authentication, validation and other utilities.
- src/lib — JavaFX libraries, JDBC drivers, JasperReports, artwork and SQL script.

## Development

The historical Ant build imports nbproject/build-impl.xml, which is absent from the checked-in root. Restore the original NetBeans project metadata or migrate the build before attempting compilation. Use a compatible Java/JavaFX environment, review bundled library compatibility and initialize an isolated database using src/lib/sql-script/smart_liquor_shop.sql after reviewing its contents. Configure local credentials securely.

No runnable build or test result is claimed. This repository documents the desktop POS component; separate mobile, Python or computer-vision components are not established by this source tree.
