import os
import duckdb
import pyarrow as pa
from pyiceberg.catalog import load_catalog
from dotenv import load_dotenv

load_dotenv()

def update_order_status():
    # Kết nối Catalog
    catalog = load_catalog(
        **{
            "type": "rest", 
            "uri": "http://localhost:8181",
            "warehouse": "warehouse",
            "s3.endpoint": "http://localhost:9000",
            "s3.access-key-id": os.getenv("MINIO_ROOT_USER"),
            "s3.secret-access-key": os.getenv("MINIO_ROOT_PASSWORD"),
            "s3.region": "us-east-1",
        }
    )

    table = catalog.load_table("ecommerce.orders")

    # Khởi tạo DuckDB Engine
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; INSTALL iceberg; LOAD iceberg;")
    con.execute(f"""
        CREATE SECRET (
            TYPE S3,
            KEY_ID '{os.getenv("MINIO_ROOT_USER")}',
            SECRET '{os.getenv("MINIO_ROOT_PASSWORD")}',
            REGION 'us-east-1',
            ENDPOINT 'localhost:9000',
            URL_STYLE 'path',
            USE_SSL false
        );
    """)

    # Thực hiện UPDATE logic bằng SQL qua DuckDB
    print("[*] Đang xử lý cập nhật trạng thái đơn hàng 101...")

    updated_df = con.execute(f"""
        SELECT 
            order_id, 
            customer_name, 
            CASE 
                WHEN order_id = 101 THEN 'Đã giao'
                ELSE status 
            END AS status,
            created_at
        FROM iceberg_scan('{table.metadata_location}')
    """).arrow().read_all()

    # Ép kiểu dữ liệu tuân thủ chuẩn Iceberg Schema
    arrow_schema = table.schema().as_arrow()
    final_data = updated_df.cast(arrow_schema)

    # Ghi đè (Overwrite) để tạo Snapshot mới trên Iceberg
    table.overwrite(final_data)
    print("[+] Đã cập nhật thành công và tạo Snapshot mới!")

if __name__ == "__main__":
    update_order_status()