import pandas as pd
import pyodbc
from datetime import datetime
import logging

# ============================================
# SETUP: Logging Configuration
# ============================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('../logs/etl_run.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================
# DATABASE CONNECTION
# ============================================
def get_db_connection():
    """Establish connection to SQL Server LocalDB"""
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
        return pyodbc.connect(conn_str)
    except:
        # Try alternative driver
        driver = '{SQL Server}'
        conn_str = (
            f'DRIVER={driver};'
            f'SERVER={server};'
            f'DATABASE={database};'
            f'Trusted_Connection=yes;'
            f'TrustServerCertificate=yes;'
        )
        return pyodbc.connect(conn_str)

# ============================================
# EXTRACT: Read CSV Files
# ============================================
def extract_data():
    """Load CSV files into pandas DataFrames"""
    logger.info("📥 EXTRACT: Loading CSV files...")
    
    try:
        borrowers_df = pd.read_csv('../data/borrowers.csv')
        loans_df = pd.read_csv('../data/loans.csv')
        payments_df = pd.read_csv('../data/payments.csv')
        
        logger.info(f"   ✓ Loaded {len(borrowers_df)} borrowers")
        logger.info(f"   ✓ Loaded {len(loans_df)} loans")
        logger.info(f"   ✓ Loaded {len(payments_df)} payments")
        
        return borrowers_df, loans_df, payments_df
    
    except Exception as e:
        logger.error(f"❌ Extract failed: {e}")
        raise

# ============================================
# TRANSFORM: Clean and Enrich Data
# ============================================
def transform_borrowers(df):
    """Clean and validate borrower data"""
    logger.info("🔄 TRANSFORM: Processing borrowers...")
    
    # Remove duplicates
    initial_count = len(df)
    df = df.drop_duplicates(subset=['borrower_id'])
    if len(df) < initial_count:
        logger.warning(f"   ⚠️ Removed {initial_count - len(df)} duplicate borrowers")
    
    # Handle missing values
    df['email'] = df['email'].fillna('unknown@email.com')
    df['credit_score'] = df['credit_score'].fillna(0)
    
    # Convert dates
    df['enrollment_date'] = pd.to_datetime(df['enrollment_date'])
    
    logger.info(f"   ✓ Transformed {len(df)} borrowers")
    return df

def transform_loans(df):
    """Clean and validate loan data"""
    logger.info("🔄 TRANSFORM: Processing loans...")
    
    # Remove duplicates
    initial_count = len(df)
    df = df.drop_duplicates(subset=['loan_id'])
    if len(df) < initial_count:
        logger.warning(f"   ⚠️ Removed {initial_count - len(df)} duplicate loans")
    
    # Convert dates
    df['disbursement_date'] = pd.to_datetime(df['disbursement_date'])
    
    # Validate amounts (no negative balances)
    invalid_loans = df[df['current_balance'] < 0]
    if len(invalid_loans) > 0:
        logger.warning(f"   ⚠️ Found {len(invalid_loans)} loans with negative balance")
        df = df[df['current_balance'] >= 0]
    
    logger.info(f"   ✓ Transformed {len(df)} loans")
    return df

def transform_payments(df, loans_df):
    """Clean, validate, and enrich payment data"""
    logger.info("🔄 TRANSFORM: Processing payments...")
    
    # Remove duplicates
    initial_count = len(df)
    df = df.drop_duplicates(subset=['payment_id'])
    if len(df) < initial_count:
        logger.warning(f"   ⚠️ Removed {initial_count - len(df)} duplicate payments")
    
    # Convert dates
    df['payment_date'] = pd.to_datetime(df['payment_date'])
    
    # Calculate days delinquent
    # Join with loans to get disbursement dates
    df = df.merge(loans_df[['loan_id', 'disbursement_date']], on='loan_id', how='left')
    
    # Calculate days since disbursement
    df['days_since_disbursement'] = (df['payment_date'] - df['disbursement_date']).dt.days
    
    # Simple delinquency calculation (if payment is more than 30 days after expected)
    # In real scenarios, this would be more complex
    df['days_delinquent'] = df['days_since_disbursement'].apply(
        lambda x: max(0, (x % 30)) if x > 60 else 0
    )
    
    # Data Quality Flag: Suspicious payments
    # Flag payments that are unusually large or have mismatched amounts
    df['is_suspicious'] = (
        (df['payment_amount'] > 5000) |  # Very large payment
        (df['payment_amount'] != df['principal_applied'] + df['interest_applied'])  # Mismatch
    ).astype(int)
    
    suspicious_count = df['is_suspicious'].sum()
    if suspicious_count > 0:
        logger.warning(f"   ⚠️ Flagged {suspicious_count} suspicious payments")
    
    # Drop temporary columns
    df = df.drop(columns=['disbursement_date', 'days_since_disbursement'])
    
    logger.info(f"   ✓ Transformed {len(df)} payments")
    return df

# ============================================
# LOAD: Insert Data into Database
# ============================================
def load_borrowers(df, conn):
    """Load borrowers into dim_borrowers table"""
    logger.info("📤 LOAD: Inserting borrowers...")
    
    cursor = conn.cursor()
    
    insert_query = """
        INSERT INTO dim_borrowers 
        (borrower_id, first_name, last_name, email, enrollment_date, credit_score)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    
    rows_inserted = 0
    for _, row in df.iterrows():
        try:
            cursor.execute(insert_query, 
                         row['borrower_id'], row['first_name'], row['last_name'],
                         row['email'], row['enrollment_date'], row['credit_score'])
            rows_inserted += 1
        except pyodbc.IntegrityError:
            # Skip duplicate borrower_id
            pass
    
    conn.commit()
    logger.info(f"   ✓ Inserted {rows_inserted} borrowers")

def load_loans(df, conn):
    """Load loans into dim_loans table"""
    logger.info("📤 LOAD: Inserting loans...")
    
    cursor = conn.cursor()
    
    insert_query = """
        INSERT INTO dim_loans 
        (loan_id, borrower_id, loan_type, original_amount, current_balance, 
         interest_rate, disbursement_date, repayment_plan, loan_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    rows_inserted = 0
    for _, row in df.iterrows():
        try:
            cursor.execute(insert_query,
                         row['loan_id'], row['borrower_id'], row['loan_type'],
                         row['original_amount'], row['current_balance'], row['interest_rate'],
                         row['disbursement_date'], row['repayment_plan'], row['loan_status'])
            rows_inserted += 1
        except pyodbc.IntegrityError:
            # Skip duplicate loan_id or missing borrower
            pass
    
    conn.commit()
    logger.info(f"   ✓ Inserted {rows_inserted} loans")

def load_payments(df, conn):
    """Load payments into fact_payments table"""
    logger.info("📤 LOAD: Inserting payments...")
    
    cursor = conn.cursor()
    
    insert_query = """
        INSERT INTO fact_payments 
        (payment_id, loan_id, payment_date, payment_amount, principal_applied,
         interest_applied, payment_method, payment_status, late_fee, 
         days_delinquent, is_suspicious)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    rows_inserted = 0
    for _, row in df.iterrows():
        try:
            cursor.execute(insert_query,
                         row['payment_id'], row['loan_id'], row['payment_date'],
                         row['payment_amount'], row['principal_applied'], row['interest_applied'],
                         row['payment_method'], row['payment_status'], row['late_fee'],
                         row['days_delinquent'], row['is_suspicious'])
            rows_inserted += 1
        except pyodbc.IntegrityError:
            # Skip duplicate payment_id or missing loan
            pass
    
    conn.commit()
    logger.info(f"   ✓ Inserted {rows_inserted} payments")

def create_payment_summary(conn):
    """Generate aggregated payment summary"""
    logger.info("📊 Creating payment summary...")
    
    cursor = conn.cursor()
    
    summary_query = """
        INSERT INTO fact_payment_summary 
        (summary_date, loan_type, total_payments, total_payment_amount,
         total_principal, total_interest, avg_payment_amount, 
         posted_count, failed_count)
        SELECT 
            p.payment_date,
            l.loan_type,
            COUNT(*) as total_payments,
            SUM(p.payment_amount) as total_payment_amount,
            SUM(p.principal_applied) as total_principal,
            SUM(p.interest_applied) as total_interest,
            AVG(p.payment_amount) as avg_payment_amount,
            SUM(CASE WHEN p.payment_status = 'Posted' THEN 1 ELSE 0 END) as posted_count,
            SUM(CASE WHEN p.payment_status = 'Failed' THEN 1 ELSE 0 END) as failed_count
        FROM fact_payments p
        JOIN dim_loans l ON p.loan_id = l.loan_id
        WHERE NOT EXISTS (
            SELECT 1 FROM fact_payment_summary s 
            WHERE s.summary_date = p.payment_date AND s.loan_type = l.loan_type
        )
        GROUP BY p.payment_date, l.loan_type
    """
    
    cursor.execute(summary_query)
    rows_created = cursor.rowcount
    conn.commit()
    
    logger.info(f"   ✓ Created {rows_created} summary records")

# ============================================
# MAIN ETL ORCHESTRATION
# ============================================
def run_etl():
    """Main ETL pipeline execution"""
    start_time = datetime.now()
    logger.info("="*60)
    logger.info("🚀 Starting MOHELA ETL Pipeline")
    logger.info(f"⏰ Start Time: {start_time}")
    logger.info("="*60)
    
    try:
        # EXTRACT
        borrowers_df, loans_df, payments_df = extract_data()
        
        # TRANSFORM
        borrowers_df = transform_borrowers(borrowers_df)
        loans_df = transform_loans(loans_df)
        payments_df = transform_payments(payments_df, loans_df)
        
        # LOAD
        conn = get_db_connection()
        load_borrowers(borrowers_df, conn)
        load_loans(loans_df, conn)
        load_payments(payments_df, conn)
        create_payment_summary(conn)
        conn.close()
        
        # SUCCESS
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("="*60)
        logger.info("✅ ETL Pipeline Completed Successfully!")
        logger.info(f"⏱️ Duration: {duration:.2f} seconds")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"❌ ETL Pipeline Failed: {e}")
        raise

if __name__ == "__main__":
    run_etl()