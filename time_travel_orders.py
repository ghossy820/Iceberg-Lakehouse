import os
from pyiceberg.catalog import load_catalog
from dotenv import load_dotenv

load_dotenv()

def time_travel_demo():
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

    print("[*] Lịch sử các phiên bản của bảng:")
    snapshots = table.snapshots()
    for idx, snap in enumerate(snapshots):
        print(f"  - Lần {idx + 1}: Snapshot ID = {snap.snapshot_id}")
    
    if len(snapshots) < 2:
        print("[-] Bảng chưa có đủ lịch sử để quay ngược thời gian.")
        return

    first_snapshot_id = snapshots[0].snapshot_id

    print(f"\n[*] Đang khởi động cỗ máy thời gian quay về Snapshot: {first_snapshot_id}...")

    df_past = table.scan(snapshot_id=first_snapshot_id).to_pandas()

    print("\n=== KẾT QUẢ: DỮ LIỆU TRONG QUÁ KHỨ (Trước khi Update) ===")
    print(df_past.to_markdown(index=False))

    print("\n=== KẾT QUẢ: DỮ LIỆU HIỆN TẠI (Sau khi Update) ===")
    df_current = table.scan().to_pandas()
    print(df_current.to_markdown(index=False))

if __name__ == "__main__":
    time_travel_demo()