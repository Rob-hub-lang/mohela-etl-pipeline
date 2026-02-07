\# MOHELA Student Loan Payment Processing ETL Pipeline



\## Project Overview

This project demonstrates a complete ETL (Extract, Transform, Load) pipeline for processing student loan payment data, simulating the data engineering work performed at MOHELA, a federal student loan servicer.



\## Business Context

MOHELA processes millions of student loan payments monthly. This pipeline:

\- Extracts daily payment transaction files

\- Transforms and validates the data

\- Loads it into a data warehouse

\- Generates business intelligence reports



\## Technologies Used

\- \*\*Python 3.x\*\*: Data transformation and ETL orchestration

\- \*\*pandas\*\*: Data manipulation and analysis

\- \*\*SQL Server LocalDB\*\*: Data warehouse

\- \*\*pyodbc\*\*: Database connectivity

\- \*\*SQL\*\*: Data modeling and business intelligence queries



\## Project Structure

```

mohela\_etl\_project/

├── data/                  # Source CSV files

│   ├── borrowers.csv

│   ├── loans.csv

│   └── payments.csv

├── scripts/               # Python ETL scripts

│   ├── generate\_sample\_data.py

│   ├── create\_schema.py

│   ├── etl\_pipeline.py

│   └── run\_analysis.py

├── sql/                   # SQL scripts

│   ├── create\_tables.sql

│   └── analysis\_queries.sql

├── logs/                  # ETL execution logs

└── output/               # Reports and results

```



\## Database Schema



\### Dimensional Model (Star Schema)



\*\*Dimension Tables:\*\*

\- `dim\_borrowers`: Borrower master data

\- `dim\_loans`: Loan master data



\*\*Fact Tables:\*\*

\- `fact\_payments`: Individual payment transactions

\- `fact\_payment\_summary`: Aggregated daily metrics



\## Key Features



\### ETL Pipeline Capabilities

1\. \*\*Data Extraction\*\*: Reads CSV files from multiple sources

2\. \*\*Data Transformation\*\*:

&nbsp;  - Data cleaning (duplicates, nulls, invalid values)

&nbsp;  - Calculated fields (days delinquent)

&nbsp;  - Data quality checks (suspicious payment flagging)

3\. \*\*Data Loading\*\*: Inserts into normalized database tables

4\. \*\*Aggregation\*\*: Creates daily payment summaries

5\. \*\*Error Handling\*\*: Comprehensive logging and exception handling



\### Data Quality Checks

\- Duplicate record detection

\- Negative balance validation

\- Payment amount reconciliation

\- Suspicious transaction flagging (>$5000 or amount mismatches)



\### Business Intelligence Queries

1\. Payment processing summary

2\. Payment volume by loan type

3\. Delinquency analysis

4\. Payment method performance

5\. Suspicious payments review

6\. Loan portfolio overview

7\. Daily payment trends

8\. Borrower risk profiles



\## How to Run



\### Prerequisites

```bash

\# Install required packages

pip install pandas pyodbc sqlalchemy

```



\### Step 1: Generate Sample Data

```bash

cd scripts

python generate\_sample\_data.py

```



\### Step 2: Create Database Schema

```bash

python create\_schema.py

```



\### Step 3: Run ETL Pipeline

```bash

python etl\_pipeline.py

```



\### Step 4: Run Analysis Queries

```bash

python run\_analysis.py

```



\## Sample Results



\*\*Pipeline Performance:\*\*

\- Processes 850+ records in < 1 second

\- 100 borrowers loaded

\- 250 loans loaded

\- 500 payments processed

\- 121 summary records created



\*\*Data Quality:\*\*

\- 99 suspicious payments flagged

\- 0 duplicate records

\- 100% referential integrity maintained



\## Skills Demonstrated

\- ✅ SQL: Database design, complex queries, joins, aggregations

\- ✅ Python: pandas, data transformation, database connectivity

\- ✅ ETL: Extract, Transform, Load pipeline development

\- ✅ Data Modeling: Dimensional modeling (star schema)

\- ✅ Data Quality: Validation rules, error handling

\- ✅ Business Intelligence: Analytical queries for stakeholders

\- ✅ Documentation: Clear code comments and README



\## Improvements for Production

1\. Incremental loading (not full refresh)

2\. Error recovery and retry logic

3\. Performance optimization (bulk inserts)

4\. Data lineage tracking

5\. Automated scheduling (Apache Airflow)

6\. Unit testing

7\. Monitoring and alerting



\## Author

Created as a hands-on project to demonstrate data engineering skills for the MOHELA Junior Data Engineer position.



\## Date

February 2026

