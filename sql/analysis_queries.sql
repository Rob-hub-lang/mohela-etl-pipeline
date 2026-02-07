-- ============================================
-- MOHELA Loan Servicing Analysis Queries
-- Business Intelligence & Reporting
-- ============================================

USE mohela_loan_db;
GO

-- ============================================
-- QUERY 1: Payment Processing Summary
-- How many payments were processed and what's the total volume?
-- ============================================
SELECT 
    COUNT(*) as total_payments,
    SUM(payment_amount) as total_payment_volume,
    AVG(payment_amount) as avg_payment_amount,
    MIN(payment_amount) as min_payment,
    MAX(payment_amount) as max_payment
FROM fact_payments
WHERE payment_status = 'Posted';

PRINT 'Query 1: Payment Processing Summary - DONE';
GO

-- ============================================
-- QUERY 2: Payment Volume by Loan Type
-- Which loan types generate the most payment activity?
-- ============================================
SELECT 
    l.loan_type,
    COUNT(p.payment_id) as payment_count,
    SUM(p.payment_amount) as total_payments,
    AVG(p.payment_amount) as avg_payment,
    SUM(p.principal_applied) as total_principal,
    SUM(p.interest_applied) as total_interest
FROM fact_payments p
JOIN dim_loans l ON p.loan_id = l.loan_id
WHERE p.payment_status = 'Posted'
GROUP BY l.loan_type
ORDER BY total_payments DESC;

PRINT 'Query 2: Payment Volume by Loan Type - DONE';
GO

-- ============================================
-- QUERY 3: Delinquency Analysis
-- Which borrowers have payments 30+ days delinquent?
-- ============================================
SELECT 
    b.borrower_id,
    b.first_name,
    b.last_name,
    b.email,
    COUNT(p.payment_id) as delinquent_payments,
    MAX(p.days_delinquent) as max_days_delinquent,
    SUM(p.payment_amount) as total_delinquent_amount
FROM fact_payments p
JOIN dim_loans l ON p.loan_id = l.loan_id
JOIN dim_borrowers b ON l.borrower_id = b.borrower_id
WHERE p.days_delinquent >= 30
GROUP BY b.borrower_id, b.first_name, b.last_name, b.email
ORDER BY max_days_delinquent DESC;

PRINT 'Query 3: Delinquency Analysis - DONE';
GO

-- ============================================
-- QUERY 4: Payment Method Performance
-- What payment methods are most popular and reliable?
-- ============================================
SELECT 
    payment_method,
    COUNT(*) as total_transactions,
    SUM(CASE WHEN payment_status = 'Posted' THEN 1 ELSE 0 END) as successful,
    SUM(CASE WHEN payment_status = 'Failed' THEN 1 ELSE 0 END) as failed,
    CAST(SUM(CASE WHEN payment_status = 'Posted' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as success_rate,
    SUM(payment_amount) as total_volume
FROM fact_payments
GROUP BY payment_method
ORDER BY total_transactions DESC;

PRINT 'Query 4: Payment Method Performance - DONE';
GO

-- ============================================
-- QUERY 5: Suspicious Payments Review
-- Which payments were flagged for review?
-- ============================================
SELECT 
    p.payment_id,
    p.loan_id,
    b.first_name + ' ' + b.last_name as borrower_name,
    p.payment_date,
    p.payment_amount,
    p.principal_applied,
    p.interest_applied,
    p.payment_status,
    CASE 
        WHEN p.payment_amount > 5000 THEN 'Large Payment'
        WHEN p.payment_amount != p.principal_applied + p.interest_applied THEN 'Amount Mismatch'
        ELSE 'Other'
    END as flag_reason
FROM fact_payments p
JOIN dim_loans l ON p.loan_id = l.loan_id
JOIN dim_borrowers b ON l.borrower_id = b.borrower_id
WHERE p.is_suspicious = 1
ORDER BY p.payment_amount DESC;

PRINT 'Query 5: Suspicious Payments Review - DONE';
GO

-- ============================================
-- QUERY 6: Loan Portfolio Overview
-- What's the current state of the loan portfolio?
-- ============================================
SELECT 
    loan_status,
    loan_type,
    COUNT(*) as loan_count,
    SUM(original_amount) as total_original,
    SUM(current_balance) as total_current_balance,
    AVG(interest_rate) as avg_interest_rate,
    SUM(original_amount) - SUM(current_balance) as total_paid_down
FROM dim_loans
GROUP BY loan_status, loan_type
ORDER BY loan_status, loan_count DESC;

PRINT 'Query 6: Loan Portfolio Overview - DONE';
GO

-- ============================================
-- QUERY 7: Daily Payment Summary Trends
-- How do payment volumes vary by date?
-- ============================================
SELECT TOP 10
    summary_date,
    loan_type,
    total_payments,
    total_payment_amount,
    avg_payment_amount,
    posted_count,
    failed_count,
    CAST(failed_count * 100.0 / total_payments AS DECIMAL(5,2)) as failure_rate
FROM fact_payment_summary
ORDER BY summary_date DESC, total_payment_amount DESC;

PRINT 'Query 7: Daily Payment Summary Trends - DONE';
GO

-- ============================================
-- QUERY 8: Borrower Risk Profile
-- Which borrowers have the highest risk indicators?
-- ============================================
SELECT TOP 10
    b.borrower_id,
    b.first_name + ' ' + b.last_name as borrower_name,
    b.credit_score,
    COUNT(DISTINCT l.loan_id) as total_loans,
    SUM(l.current_balance) as total_balance,
    AVG(l.interest_rate) as avg_interest_rate,
    SUM(CASE WHEN p.is_suspicious = 1 THEN 1 ELSE 0 END) as suspicious_payments,
    MAX(p.days_delinquent) as max_delinquency
FROM dim_borrowers b
LEFT JOIN dim_loans l ON b.borrower_id = l.borrower_id
LEFT JOIN fact_payments p ON l.loan_id = p.loan_id
GROUP BY b.borrower_id, b.first_name, b.last_name, b.credit_score
ORDER BY total_balance DESC;

PRINT 'Query 8: Borrower Risk Profile - DONE';
GO

PRINT '============================================';
PRINT 'All Analysis Queries Completed Successfully!';
PRINT '============================================';