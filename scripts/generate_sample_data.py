import pandas as pd
import random
from datetime import datetime, timedelta

print("🔄 Generating sample MOHELA loan data...")

# Set random seed for reproducibility
random.seed(42)

# Generate Borrowers Data
print("📋 Creating borrowers...")
borrower_ids = [f"B{str(i).zfill(6)}" for i in range(1, 101)]  # 100 borrowers
borrowers_data = {
    'borrower_id': borrower_ids,
    'first_name': [random.choice(['John', 'Jane', 'Michael', 'Emily', 'David', 'Sarah', 
                                   'James', 'Maria', 'Robert', 'Lisa']) for _ in range(100)],
    'last_name': [random.choice(['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 
                                  'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']) for _ in range(100)],
    'email': [f"borrower{i}@email.com" for i in range(1, 101)],
    'enrollment_date': [(datetime.now() - timedelta(days=random.randint(365, 3650))).strftime('%Y-%m-%d') 
                        for _ in range(100)],
    'credit_score': [random.randint(550, 850) for _ in range(100)]
}
borrowers_df = pd.DataFrame(borrowers_data)

# Generate Loans Data
print("💰 Creating loans...")
loan_ids = [f"L{str(i).zfill(8)}" for i in range(1, 251)]  # 250 loans
loan_types = ['Direct Subsidized', 'Direct Unsubsidized', 'Direct PLUS', 'Direct Consolidation']
repayment_plans = ['Standard', 'Graduated', 'Extended', 'Income-Driven', 'PAYE']
loan_statuses = ['Active', 'Active', 'Active', 'Active', 'Deferred', 'Forbearance', 'In Grace']

loans_data = {
    'loan_id': loan_ids,
    'borrower_id': [random.choice(borrower_ids) for _ in range(250)],
    'loan_type': [random.choice(loan_types) for _ in range(250)],
    'original_amount': [round(random.uniform(5000, 75000), 2) for _ in range(250)],
    'current_balance': [],  # Will calculate below
    'interest_rate': [round(random.uniform(3.5, 7.5), 2) for _ in range(250)],
    'disbursement_date': [(datetime.now() - timedelta(days=random.randint(730, 3650))).strftime('%Y-%m-%d') 
                          for _ in range(250)],
    'repayment_plan': [random.choice(repayment_plans) for _ in range(250)],
    'loan_status': [random.choice(loan_statuses) for _ in range(250)]
}

# Calculate current balance (between 20% and 95% of original)
for original in loans_data['original_amount']:
    remaining_pct = random.uniform(0.2, 0.95)
    loans_data['current_balance'].append(round(original * remaining_pct, 2))

loans_df = pd.DataFrame(loans_data)

# Generate Payment Transactions (last 30 days)
print("💳 Creating payment transactions...")
payment_ids = [f"P{str(i).zfill(10)}" for i in range(1, 501)]  # 500 payments
payment_statuses = ['Posted', 'Posted', 'Posted', 'Posted', 'Pending', 'Failed', 'Reversed']
payment_methods = ['ACH', 'ACH', 'ACH', 'Debit Card', 'Credit Card', 'Check', 'Money Order']

payments_data = {
    'payment_id': payment_ids,
    'loan_id': [random.choice(loan_ids) for _ in range(500)],
    'payment_date': [(datetime.now() - timedelta(days=random.randint(0, 30))).strftime('%Y-%m-%d') 
                     for _ in range(500)],
    'payment_amount': [round(random.uniform(50, 1500), 2) for _ in range(500)],
    'principal_applied': [],  # Will calculate below
    'interest_applied': [],   # Will calculate below
    'payment_method': [random.choice(payment_methods) for _ in range(500)],
    'payment_status': [random.choice(payment_statuses) for _ in range(500)],
    'late_fee': [round(random.choice([0, 0, 0, 0, 25, 35]), 2) for _ in range(500)]
}

# Calculate principal/interest split (typically 60-80% principal, rest interest)
for amount in payments_data['payment_amount']:
    principal_pct = random.uniform(0.6, 0.8)
    principal = round(amount * principal_pct, 2)
    interest = round(amount - principal, 2)
    payments_data['principal_applied'].append(principal)
    payments_data['interest_applied'].append(interest)

payments_df = pd.DataFrame(payments_data)

# Save to CSV files in the data folder
print("💾 Saving CSV files...")
borrowers_df.to_csv('../data/borrowers.csv', index=False)
loans_df.to_csv('../data/loans.csv', index=False)
payments_df.to_csv('../data/payments.csv', index=False)

print("\n✅ Sample data generated successfully!")
print(f"📊 Created:")
print(f"   - {len(borrowers_df)} borrowers → data/borrowers.csv")
print(f"   - {len(loans_df)} loans → data/loans.csv")
print(f"   - {len(payments_df)} payments → data/payments.csv")
print("\n🎯 Ready for Step 3: Database Schema Design!")