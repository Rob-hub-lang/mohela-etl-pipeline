import pyodbc

server = '(localdb)\\MSSQLLocalDB'
driver = '{ODBC Driver 17 for SQL Server}'

# Connect to master database first
conn_str = (
    f'DRIVER={driver};'
    f'SERVER={server};'
    f'DATABASE=master;'
    f'Trusted_Connection=yes;'
    f'TrustServerCertificate=yes;'
)

try:
    conn = pyodbc.connect(conn_str)
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Create database
    cursor.execute("CREATE DATABASE mohela_loan_db")
    print("✅ Database 'mohela_loan_db' created successfully!")
    
    conn.close()
    
except Exception as e:
    if "already exists" in str(e):
        print("✅ Database already exists!")
    else:
        print(f"❌ Error: {e}")
        # Try with SQL Server driver
        try:
            driver = '{SQL Server}'
            conn_str = (
                f'DRIVER={driver};'
                f'SERVER={server};'
                f'DATABASE=master;'
                f'Trusted_Connection=yes;'
                f'TrustServerCertificate=yes;'
            )
            conn = pyodbc.connect(conn_str)
            conn.autocommit = True
            cursor = conn.cursor()
            cursor.execute("CREATE DATABASE mohela_loan_db")
            print("✅ Database created with SQL Server driver!")
            conn.close()
        except Exception as e2:
            print(f"❌ Still failed: {e2}")