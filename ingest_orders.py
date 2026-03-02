import os
import pyarrow as pa
from pyiceberg.catalog import load_catalog
from pyiceberg.schema import Schema
from pyiceberg.types import (
    TimestampType,
    IntegerType,
    StringType,
    NestedField,
)
from datetime import datetime, timezone
from dotenv import load_dotenv

# Tải biến môi trường
load_dotenv()

# Khởi tạo kết nối với Nessie Catalog thông qua chuẩn Iceberg REST API
catalog = load_catalog(
    "default",
    **{
        "type": "rest", 
        "uri": "http://localhost:8181", # Đường dẫn CHUẨN
        "s3.endpoint": "http://localhost:9000",
        "s3.access-key-id": os.getenv("MINIO_ROOT_USER"),
        "s3.secret-access-key": os.getenv("MINIO_ROOT_PASSWORD"),
        "s3.region": "us-east-1",
        "s3.verify": "false",
    }
)

def create_and_ingest_data():
    # Định nghĩa Schema
    schema = Schema(
        NestedField(field_id=1, name="order_id", field_type=IntegerType(), required=True),
        NestedField(field_id=2, name="customer_name", field_type=StringType(), required=False),
        NestedField(field_id=3, name="status", field_type=StringType(), required=True),
        NestedField(field_id=4, name="created_at", field_type=TimestampType(), required=True), 
    )

    namespace = "ecommerce"
    table_name = "orders"
    identifier = f"{namespace}.{table_name}"

    # Tạo Namespace
    try:
        catalog.create_namespace(namespace)
        print(f"[*] Đã tạo namespace: {namespace}")
    except Exception:
        pass

    # Tạo hoặc Tải bảng
    try:
        table = catalog.create_table(
            identifier=identifier,
            schema=schema,
            location="s3://warehouse/ecommerce/orders"
        )
        print(f"[*] Đã tạo bảng Iceberg: {identifier}")
    except Exception:
        table = catalog.load_table(identifier)
        print(f"[*] Bảng {identifier} đã tồn tại, tiến hành ghi thêm dữ liệu.")

    # Giả lập dữ liệu mới
    now = datetime.now()

    arrow_schema = table.schema().as_arrow()

    data = pa.Table.from_pydict({
        "order_id": [101, 102, 103],
        "customer_name": ["Nguyen Van A", "Tran Thi B", "Le Van C"],
        "status": ["Chờ xử lý", "Chờ xử lý", "Chờ xử lý"],
        "created_at": [now, now, now]
    }, schema=arrow_schema)

    # Ghi dữ liệu
    table.append(data)
    print(f"[+] Đã ghi thành công {len(data)} dòng dữ liệu vào bảng {identifier}!")

if __name__ == "__main__":
    create_and_ingest_data()