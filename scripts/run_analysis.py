import pyodbc

print("=" * 60)
print("Running MOHELA Data Analysis Queries")
print("=" * 60)

# Connection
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
    conn = pyodbc.connect(conn_str)
except:
    driver = '{SQL Server}'
    conn_str = (
        f'DRIVER={driver};'
        f'SERVER={server};'
        f'DATABASE={database};'
        f'Trusted_Connection=yes;'
        f'TrustServerCertificate=yes;'
    )
    conn = pyodbc.connect(conn_str)

cursor = conn.cursor()

# Read and execute SQL file
with open('../sql/analysis_queries.sql', 'r') as file:
    sql_script = file.read()

# Split by GO and execute
commands = sql_script.split('GO')

for command in commands:
    command = command.strip()
    if command:
        try:
            cursor.execute(command)
            
            # Fetch results if available
            if cursor.description:
                columns = [column[0] for column in cursor.description]
                results = cursor.fetchall()
                
                if results:
                    print("\n" + "-" * 60)
                    print(" | ".join(columns))
                    print("-" * 60)
                    for row in results[:10]:  # Show first 10 rows
                        print(" | ".join(str(x) for x in row))
                    if len(results) > 10:
                        print(f"... ({len(results) - 10} more rows)")
        except Exception as e:
            if "PRINT" not in command:
                print(f"Error: {e}")

conn.close()
print("\n" + "=" * 60)
print("Analysis Complete!")
print("=" * 60)