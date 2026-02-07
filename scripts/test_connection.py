import pyodbc

# LocalDB connection settings
server = '(localdb)\\MSSQLLocalDB'  # Notice the double backslash
database = 'mohela_loan_db'
driver = '{ODBC Driver 17 for SQL Server}'

# Connection string for LocalDB
conn_str = (
    f'DRIVER={driver};'
    f'SERVER={server};'
    f'DATABASE={database};'
    f'Trusted_Connection=yes;'
    f'TrustServerCertificate=yes;'
)

try:
    conn = pyodbc.connect(conn_str)
    print("✅ SUCCESS! Connected to SQL Server LocalDB")
    
    cursor = conn.cursor()
    cursor.execute("SELECT @@VERSION")
    row = cursor.fetchone()
    print(f"\n📊 SQL Server Version: {row[0][:80]}...")
    
    cursor.execute("SELECT DB_NAME()")
    db = cursor.fetchone()
    print(f"📁 Connected to database: {db[0]}")
    
    conn.close()
    print("\n🎉 Your environment is ready!")
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print(f"\n🔧 Trying alternative driver...")
    
    # Try with SQL Server driver if ODBC Driver 17 doesn't work
    try:
        driver = '{SQL Server}'
        conn_str = (
            f'DRIVER={driver};'
            f'SERVER={server};'
            f'DATABASE={database};'
            f'Trusted_Connection=yes;'
            f'TrustServerCertificate=yes;'
        )
        conn = pyodbc.connect(conn_str)
        print("✅ SUCCESS with SQL Server driver!")
        conn.close()
    except Exception as e2:
        print(f"❌ Still failed: {e2}")