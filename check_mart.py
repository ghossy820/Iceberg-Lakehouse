import duckdb

def check_results():
    print("[*] Đang kết nối vào Data Mart...")

    con = duckdb.connect('dbt_lakehouse/data_mart.duckdb')

    result = con.sql("SELECT * FROM mart_order_summary").df()

    print("\n=== BÁO CÁO TỔNG HỢP ĐƠN HÀNG (DATA MART) ===")
    print(result.to_markdown(index=False))

if __name__ == "__main__":
    check_results()