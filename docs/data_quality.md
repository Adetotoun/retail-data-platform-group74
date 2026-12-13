# Data Quality Report

## Overview

This report documents data quality issues identified during the development of the Retail Data Platform ELT pipeline and the decisions made to handle them.

Data quality checks were performed across the source PostgreSQL database, staging layer, and dbt analytics models.

The checks focused on completeness, uniqueness, consistency, validity, and referential integrity.

## Data Quality Issues and Resolutions

| Data Quality Issue | Findings | Handling  |
|---|---|---|
| Duplicate customer records | 310 source customer records were mapped to 300 canonical customers. | Implemented customer identity mapping using `map_customer_identity` to consolidate duplicate customer identities in the analytics layer. |
| Missing customer contact details | 15 customers had missing email addresses, while 12 had missing phone numbers. | Preserved the source records and retained missing values rather than inventing contact information. |
| Missing product cost prices | 5 out of 48 products had missing cost prices. | Preserved missing values instead of assuming or generating cost prices. |
| Order item amount inconsistencies | 3 order item records had `net_amount` greater than `gross_amount`. | Retained the original values and identified the records for further investigation rather than silently modifying financial data. |
| Missing payment dates | 302 payment records had missing `paid_at` dates. | Preserved nullable payment dates, particularly where payment status did not indicate a successful payment. |
| Negative completed order amount | One completed order (order ID 300) had a negative order amount of ₦5,500. | Preserved the transaction and included it in completed-order revenue calculations rather than silently excluding it. |

## Data Quality Validation

dbt tests were implemented to validate the transformed warehouse data.

The validation covered:

- Uniqueness of key identifiers.
- Not-null constraints on required fields.
- Customer identity mapping.
- Consistency of analytical models.
- Relationships between fact and dimension models.

The project successfully completed a full dbt build with:

| Validation Metric | Result |
|---|---:|
| dbt models | 20 |
| Data tests | 67 |
| Successful operations | 87 |
| Warnings | 0 |
| Errors | 0 |

## Data Quality Approach

The project follows these principles:

1. **Preserve source data:** Missing or unusual values are not automatically replaced with assumptions.
2. **Transform deliberately:** Data standardisation and customer identity resolution happen in the analytics layer.
3. **Validate continuously:** dbt tests help identify data quality issues during model execution.
4. **Maintain transparency:** Business reporting rules explicitly account for exceptional records and payment statuses.

## 5. Conclusion

The source data contained completeness, uniqueness, and financial consistency issues. Rather than silently modifying the source records, the pipeline preserves the raw data, applies controlled transformations, and uses dbt tests and explicit reporting rules to improve analytical reliability.