import os
import duckdb
from pyiceberg.catalog import load_catalog
from dotenv import load_dotenv

load_dotenv()

def query_iceberg_with_duckdb():
    catalog = load_catalog(
        "default",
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
    metadata_location = table.metadata_location
    print(f"[*] Đường dẫn Metadata mới nhất: {metadata_location}")

    print("[*] Đang khởi tạo DuckDB Engine...")
    con = duckdb.connect()
    con.execute("INSTALL httpfs;")
    con.execute("LOAD httpfs;")
    con.execute("INSTALL iceberg;")
    con.execute("LOAD iceberg;")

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

    print("[*] Đang thực thi truy vấn...")
    query = f"""
        SELECT 
            order_id, 
            customer_name, 
            status, 
            created_at 
        FROM iceberg_scan('{metadata_location}')
        ORDER BY order_id;
    """

    result = con.execute(query).df()
    print("\n=== KẾT QUẢ BÁO CÁO TỪ DATA LAKEHOUSE ===")
    print(result.to_markdown(index=False))

if __name__ == "__main__":
    query_iceberg_with_duckdb()