# 🧊 Open Data Lakehouse: Iceberg, MinIO, DuckDB & dbt

![Data Engineering](https://img.shields.io/badge/Data%20Engineering-Portfolio-orange)
![Apache Iceberg](https://img.shields.io/badge/Apache%20Iceberg-REST%20Catalog-blue)
![DuckDB](https://img.shields.io/badge/DuckDB-Compute-yellow)
![dbt](https://img.shields.io/badge/dbt-Transformation-FF694B)

## 📖 Tổng quan Dự án
Dự án này xây dựng một nền tảng dữ liệu tự phục vụ (Self-Service Data Platform) hiện đại, triển khai kiến trúc **Open Data Lakehouse** hoàn chỉnh hoàn toàn trên môi trường Local. Hệ thống giải quyết bài toán đọc/ghi dữ liệu đồng thời (Concurrency), đảm bảo tính nhất quán ACID, và hỗ trợ truy vấn siêu tốc mà không cần đến các Data Warehouse đắt đỏ.

**Mục tiêu cốt lõi:**
- Phân tách hoàn toàn tầng Lưu trữ (Storage) và tầng Tính toán (Compute).
- Quản lý siêu dữ liệu (Metadata) tập trung với Data Contract nghiêm ngặt.
- Tự động hóa luồng biến đổi dữ liệu (ELT) với dbt.

## 🏗️ Kiến trúc Hệ thống


- **Storage Layer:** **MinIO** giả lập AWS S3, lưu trữ dữ liệu vật lý dưới định dạng Parquet.
- **Metadata/Catalog Layer:** **Iceberg REST Catalog** quản lý trạng thái, schema, và các phiên bản (Snapshots) của bảng.
- **Ingestion Engine:** **Python & PyIceberg** kết hợp **Apache Arrow** để xác thực Schema và ghi dữ liệu thô.
- **Compute/Query Engine:** **DuckDB** quét trực tiếp file Parquet trên S3 thông qua Metadata.
- **Transformation Layer:** **dbt (Data Build Tool)** thực thi các model SQL để tổng hợp dữ liệu thành Data Mart.

## 🚀 Các tính năng nổi bật (Key Features)
- **ACID Transactions:** Thực hiện UPDATE/OVERWRITE an toàn mà không làm gián đoạn luồng đọc.
- **Schema Validation:** Ép kiểu dữ liệu nghiêm ngặt ngay tại cửa ngõ Ingestion (Ngăn chặn dữ liệu rác).
- **Time Travel:** Khả năng truy vấn lại trạng thái dữ liệu trong quá khứ thông qua các Snapshot ID.
- **Infrastructure as Code (IaC):** Quản lý toàn bộ hạ tầng bằng Docker Compose và môi trường Python bằng Poetry.

## 🛠️ Yêu cầu hệ thống (Prerequisites)
- Docker & Docker Compose
- Python 3.11+ & Poetry
- DML/DDL SQL cơ bản

## 🚦 Hướng dẫn chạy dự án (How to run)

### 1. Khởi tạo hạ tầng cốt lõi
Thiết lập các biến môi trường bảo mật trong file `.env`:
```env
MINIO_ROOT_USER=admin
MINIO_ROOT_PASSWORD=minioadmin123

Khởi động MinIO và REST Catalog:

Bash
docker compose up -d
Lưu ý: Truy cập http://localhost:9001 và tạo một bucket tên là warehouse.

2. Thiết lập môi trường Python
Bash
poetry install
poetry shell
3. Vận hành Pipeline
Chạy tuần tự các kịch bản sau để trải nghiệm vòng đời dữ liệu:

Bước 1: Nạp dữ liệu (Ingestion)

Bash
python3 ingest_orders.py
(Tạo namespace, bảng Iceberg và nạp dữ liệu thô)

Bước 2: Truy vấn trực tiếp (Query)

Bash
python3 query_orders.py
(Sử dụng DuckDB quét file Parquet qua Iceberg Catalog)

Bước 3: Cập nhật & Time Travel (ACID & Versioning)

Bash
python3 update_orders.py
python3 time_travel_orders.py
(Thay đổi trạng thái đơn hàng và dùng cỗ máy thời gian xem lại dữ liệu cũ)

Bước 4: Biến đổi dữ liệu (Transformation với dbt)

Bash
export $(grep -v '^#' .env | xargs)
cd dbt_lakehouse
dbt run
(Tổng hợp dữ liệu thành Data Mart lưu tại data_mart.duckdb)

📂 Cấu trúc thư mục (Repository Structure)
Plaintext
iceberg-lakehouse/
├── docker-compose.yml       # Cấu hình hạ tầng MinIO & REST Catalog
├── .env                     # Biến môi trường bảo mật
├── pyproject.toml           # Quản lý thư viện Python (Poetry)
├── ingest_orders.py         # Script tạo bảng và nạp dữ liệu
├── query_orders.py          # Script truy vấn bằng DuckDB
├── update_orders.py         # Script cập nhật dữ liệu (Row-level / Overwrite)
├── time_travel_orders.py    # Script demo tính năng Time Travel
├── check_mart.py            # Kịch bản nghiệm thu Data Mart
└── dbt_lakehouse/           # Thư mục dự án dbt
    ├── profiles.yml         # Cấu hình kết nối dbt -> DuckDB -> S3
    └── models/
        └── mart_order_summary.sql # Model SQL tổng hợp dữ liệu