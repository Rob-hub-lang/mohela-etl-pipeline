-- ============================================
-- MOHELA Loan Servicing Database Schema
-- Created for ETL Pipeline Project
-- ============================================

USE mohela_loan_db;
GO

-- Drop tables if they exist (for clean reruns)
IF OBJECT_ID('fact_payment_summary', 'U') IS NOT NULL DROP TABLE fact_payment_summary;
IF OBJECT_ID('fact_payments', 'U') IS NOT NULL DROP TABLE fact_payments;
IF OBJECT_ID('dim_loans', 'U') IS NOT NULL DROP TABLE dim_loans;
IF OBJECT_ID('dim_borrowers', 'U') IS NOT NULL DROP TABLE dim_borrowers;
GO

-- ============================================
-- DIMENSION TABLE: Borrowers
-- Stores borrower master data
-- ============================================
CREATE TABLE dim_borrowers (
    borrower_key INT IDENTITY(1,1) PRIMARY KEY,  -- Surrogate key
    borrower_id VARCHAR(20) NOT NULL UNIQUE,      -- Business key
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255),
    enrollment_date DATE,
    credit_score INT,
    created_date DATETIME DEFAULT GETDATE(),
    updated_date DATETIME DEFAULT GETDATE()
);

-- ============================================
-- DIMENSION TABLE: Loans
-- Stores loan master data
-- ============================================
CREATE TABLE dim_loans (
    loan_key INT IDENTITY(1,1) PRIMARY KEY,       -- Surrogate key
    loan_id VARCHAR(20) NOT NULL UNIQUE,          -- Business key
    borrower_id VARCHAR(20) NOT NULL,             -- FK to borrowers
    loan_type VARCHAR(50),
    original_amount DECIMAL(12,2),
    current_balance DECIMAL(12,2),
    interest_rate DECIMAL(5,2),
    disbursement_date DATE,
    repayment_plan VARCHAR(50),
    loan_status VARCHAR(50),
    created_date DATETIME DEFAULT GETDATE(),
    updated_date DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (borrower_id) REFERENCES dim_borrowers(borrower_id)
);

-- ============================================
-- FACT TABLE: Payments
-- Stores individual payment transactions
-- ============================================
CREATE TABLE fact_payments (
    payment_key INT IDENTITY(1,1) PRIMARY KEY,    -- Surrogate key
    payment_id VARCHAR(20) NOT NULL UNIQUE,       -- Business key
    loan_id VARCHAR(20) NOT NULL,                 -- FK to loans
    payment_date DATE,
    payment_amount DECIMAL(12,2),
    principal_applied DECIMAL(12,2),
    interest_applied DECIMAL(12,2),
    payment_method VARCHAR(50),
    payment_status VARCHAR(50),
    late_fee DECIMAL(10,2),
    days_delinquent INT,                          -- Will calculate in ETL
    is_suspicious BIT DEFAULT 0,                  -- Data quality flag
    created_date DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (loan_id) REFERENCES dim_loans(loan_id)
);

-- ============================================
-- FACT TABLE: Payment Summary
-- Aggregated daily payment metrics
-- ============================================
CREATE TABLE fact_payment_summary (
    summary_key INT IDENTITY(1,1) PRIMARY KEY,
    summary_date DATE NOT NULL,
    loan_type VARCHAR(50),
    total_payments INT,
    total_payment_amount DECIMAL(15,2),
    total_principal DECIMAL(15,2),
    total_interest DECIMAL(15,2),
    avg_payment_amount DECIMAL(12,2),
    posted_count INT,
    failed_count INT,
    created_date DATETIME DEFAULT GETDATE(),
    UNIQUE (summary_date, loan_type)
);

-- ============================================
-- INDEXES for Performance
-- ============================================
CREATE INDEX idx_payments_date ON fact_payments(payment_date);
CREATE INDEX idx_payments_status ON fact_payments(payment_status);
CREATE INDEX idx_loans_status ON dim_loans(loan_status);
CREATE INDEX idx_loans_borrower ON dim_loans(borrower_id);

PRINT '✅ Database schema created successfully!';
PRINT '📊 Tables created:';
PRINT '   - dim_borrowers (dimension)';
PRINT '   - dim_loans (dimension)';
PRINT '   - fact_payments (fact)';
PRINT '   - fact_payment_summary (fact)';
GO