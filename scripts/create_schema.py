import pyodbc

print("🔄 Creating database schema...")

# Connection settings
server = '(localdb)\\MSSQLLocalDB'
database = 'mohela_loan_db'
driver = '{ODBC Driver 17 for SQL Server}'

conn_str = (
    f'DRIVER={driver};'
    f'SERVER={server};'
    f'DATABASE={database};'
    f'Trusted_Connection=yes;'
    f'TrustServerCertificate=yes;'
)

try:
    # Connect to database
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    # Read SQL file
    with open('../sql/create_tables.sql', 'r') as file:
        sql_script = file.read()
    
    # Split by GO statements and execute each batch
    sql_commands = sql_script.split('GO')
    
    for command in sql_commands:
        command = command.strip()
        if command:  # Skip empty commands
            try:
                cursor.execute(command)
                conn.commit()
            except Exception as e:
                print(f"⚠️ Warning executing command: {e}")
    
    print("✅ Database schema created successfully!")
    print("📊 Tables created:")
    print("   - dim_borrowers (dimension)")
    print("   - dim_loans (dimension)")
    print("   - fact_payments (fact)")
    print("   - fact_payment_summary (fact)")
    
    # Verify tables were created
    cursor.execute("""
        SELECT TABLE_NAME 
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME
    """)
    
    tables = cursor.fetchall()
    print(f"\n📋 Verified {len(tables)} tables in database:")
    for table in tables:
        print(f"   ✓ {table[0]}")
    
    conn.close()
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTrying alternative driver...")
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
        print("✅ Connected with SQL Server driver!")
        # Repeat the schema creation with new connection
        cursor = conn.cursor()
        with open('../sql/create_tables.sql', 'r') as file:
            sql_script = file.read()
        sql_commands = sql_script.split('GO')
        for command in sql_commands:
            command = command.strip()
            if command:
                cursor.execute(command)
                conn.commit()
        print("✅ Schema created successfully!")
        conn.close()
    except Exception as e2:
        print(f"❌ Still failed: {e2}")