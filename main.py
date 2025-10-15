"""
main.py — ETL Pipeline Entry Point
Author: Your Name
Description: Runs Extract → Transform → Load using Pandas and PostgreSQL
for Products, Customers, and Organizations datasets.
"""

from extract import DataExtractor
from transform import DataTransformer
from load import load_to_postgres
import pandas as pd

print("🚀 Starting Business Data ETL Pipeline...")

try:
    # --------------------- EXTRACT ---------------------
    print("\n📥 Extracting data...")

    extractor_products = DataExtractor(csv_path="../data/products.csv")
    extractor_customers = DataExtractor(csv_path="../data/customers.csv")
    extractor_organizations = DataExtractor(csv_path="../data/organizations.csv")

    # Read full CSVs (or use chunks for large files)
    products = extractor_products.extract_all_csv()
    customers = extractor_customers.extract_all_csv()
    organizations = extractor_organizations.extract_all_csv()

    print("✅ All datasets extracted successfully.")

    # --------------------- TRANSFORM ---------------------
    print("\n🔧 Transforming data...")

    transformer = DataTransformer()

    # Clean datasets
    products_clean = transformer.clean_products(products)
    customers_clean = transformer.clean_customers(customers)
    organizations_clean = transformer.clean_organizations(organizations)

    # ✅ Limit to smaller subsets before merging (to prevent memory errors)
    products_clean = products_clean.head(500000)
    customers_clean = customers_clean.head(500000)
    organizations_clean = organizations_clean.head(500000)

    # Optional: Merge everything for analytics
    final_dataset = transformer.merge_datasets(products_clean, customers_clean, organizations_clean)

    print("✅ Transformation completed successfully.")

    # --------------------- LOAD ---------------------
    print("\n🚀 Loading data to PostgreSQL...")

    load_to_postgres(organizations_clean, "organizations")
    load_to_postgres(customers_clean, "customers")
    load_to_postgres(products_clean, "products")

    # Optionally also load merged analytics view
    load_to_postgres(final_dataset.head(100000), "business_dataset")  # optional, limited

    print("\n🎯 ETL Pipeline executed successfully!")

except Exception as e:
    print(f"❌ ETL Pipeline failed: {e}")
