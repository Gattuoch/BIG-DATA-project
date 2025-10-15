import pandas as pd
import numpy as np
from typing import Union, Generator


class DataTransformer:
    """
    Cleans and merges product, customer, and organization datasets.
    Automatically handles both DataFrames and generators (from chunked CSV extraction).
    """

    def __init__(self):
        print("⚙️ DataTransformer initialized for Products, Customers, and Organizations...")

    # =====================================================
    # Utility: Handle Generators or DataFrames
    # =====================================================
    def _ensure_dataframe(self, data: Union[pd.DataFrame, Generator]) -> pd.DataFrame:
        """Convert generator to DataFrame if needed."""
        if isinstance(data, Generator):
            chunks = list(data)
            if not chunks:
                print("⚠️ No data found in generator.")
                return pd.DataFrame()
            df = pd.concat(chunks, ignore_index=True)
            print(f"✅ Combined {len(chunks)} chunks into one DataFrame with {len(df)} rows.")
            return df
        elif isinstance(data, pd.DataFrame):
            return data
        else:
            raise TypeError("❌ Input must be a pandas DataFrame or a generator yielding DataFrames.")

    # =====================================================
    # Step 1: Clean Products
    # =====================================================
    def clean_products(self, products_df: Union[pd.DataFrame, Generator]) -> pd.DataFrame:
        """Clean product dataset: handle missing values, duplicates, invalid data."""
        print("🔧 Cleaning products data...")

        products_df = self._ensure_dataframe(products_df)
        if products_df.empty:
            print("⚠️ Empty products dataset.")
            return products_df

        # Drop missing critical fields
        products_df = products_df.dropna(subset=["Name", "Price", "Category"])

        # Remove duplicates
        before = len(products_df)
        products_df = products_df.drop_duplicates()
        print(f"🧹 Removed {before - len(products_df)} duplicate rows from products.")

        # Convert numeric columns
        products_df["Price"] = pd.to_numeric(products_df["Price"], errors="coerce").fillna(0)
        products_df["Stock"] = pd.to_numeric(products_df.get("Stock", 0), errors="coerce").fillna(0).astype(int)

        # Ensure price is non-negative
        products_df = products_df[products_df["Price"] >= 0]

        # Normalize text
        text_cols = ["Name", "Brand", "Category", "Color", "Size", "Currency"]
        for col in text_cols:
            if col in products_df.columns:
                products_df[col] = products_df[col].astype(str).str.strip().str.title()

        print(f"✅ Products cleaned successfully. {len(products_df)} rows remaining.")
        return products_df

    # =====================================================
    # Step 2: Clean Customers
    # =====================================================
    def clean_customers(self, customers_df: Union[pd.DataFrame, Generator]) -> pd.DataFrame:
        """Clean customer dataset."""
        print("🔧 Cleaning customers data...")

        customers_df = self._ensure_dataframe(customers_df)
        if customers_df.empty:
            print("⚠️ Empty customers dataset.")
            return customers_df

        # Drop missing essential info
        customers_df = customers_df.dropna(subset=["Customer Id", "First Name", "Email"])

        # Remove duplicates
        before = len(customers_df)
        customers_df = customers_df.drop_duplicates(subset=["Email"])
        print(f"🧹 Removed {before - len(customers_df)} duplicate customer rows.")

        # Convert date columns
        if "Subscription Date" in customers_df.columns:
            customers_df["Subscription Date"] = pd.to_datetime(customers_df["Subscription Date"], errors="coerce")

        # Normalize text
        text_cols = ["First Name", "Last Name", "City", "Country", "Company"]
        for col in text_cols:
            if col in customers_df.columns:
                customers_df[col] = customers_df[col].astype(str).str.strip().str.title()

        print(f"✅ Customers cleaned successfully. {len(customers_df)} rows remaining.")
        return customers_df

    # =====================================================
    # Step 3: Clean Organizations
    # =====================================================
    def clean_organizations(self, org_df: Union[pd.DataFrame, Generator]) -> pd.DataFrame:
        """Clean organization dataset."""
        print("🔧 Cleaning organizations data...")

        org_df = self._ensure_dataframe(org_df)
        if org_df.empty:
            print("⚠️ Empty organizations dataset.")
            return org_df

        # Drop missing core values
        org_df = org_df.dropna(subset=["Organization Id", "Name", "Country"])

        # Remove duplicates
        before = len(org_df)
        org_df = org_df.drop_duplicates(subset=["Organization Id"])
        print(f"🧹 Removed {before - len(org_df)} duplicate organization rows.")

        # Handle numeric fields
        if "Founded" in org_df.columns:
            org_df["Founded"] = pd.to_numeric(org_df["Founded"], errors="coerce").fillna(0).astype(int)
        if "Number of employees" in org_df.columns:
            org_df["Number of employees"] = (
                pd.to_numeric(org_df["Number of employees"], errors="coerce").fillna(0).astype(int)
            )

        # Normalize text fields
        text_cols = ["Name", "Country", "Industry"]
        for col in text_cols:
            if col in org_df.columns:
                org_df[col] = org_df[col].astype(str).str.strip().str.title()

        print(f"✅ Organizations cleaned successfully. {len(org_df)} rows remaining.")
        return org_df

    # =====================================================
    # Step 4: Merge Datasets (Fixed)
    # =====================================================
    def merge_datasets(self, products: pd.DataFrame, customers: pd.DataFrame, organizations: pd.DataFrame) -> pd.DataFrame:
        """
        Merge all datasets safely with explicit column handling.
        Customers ↔ Organizations via 'Company' and 'Name',
        then link Organizations ↔ Products via 'Brand'.
        """
        print("🔗 Merging datasets...")

        if products.empty or customers.empty or organizations.empty:
            print("⚠️ One or more datasets are empty. Merge may be partial.")

        # Step 1 — Merge customers ↔ organizations
        merged = customers.merge(
            organizations,
            how="left",
            left_on="Company",
            right_on="Name",
            suffixes=("_customer", "_organization")
        )

        
        if "Name_organization" not in merged.columns and "Name" in merged.columns:
            merged.rename(columns={"Name": "Name_organization"}, inplace=True)

        # Step 2 — Merge with products
        merged = merged.merge(
            products,
            how="left",
            left_on="Name_organization",
            right_on="Brand",
            suffixes=("", "_product")
        )

        print(f"✅ Merge completed. Final dataset has {len(merged)} rows and {len(merged.columns)} columns.")
        return merged

    # =====================================================
    # Step 5: Run All Transformations
    # =====================================================
    def transform_all(self, products, customers, organizations):
        """Run all cleaning and merging steps."""
        cleaned_products = self.clean_products(products)
        cleaned_customers = self.clean_customers(customers)
        cleaned_organizations = self.clean_organizations(organizations)

        final_df = self.merge_datasets(cleaned_products, cleaned_customers, cleaned_organizations)
        print("🚀 Transformation pipeline completed successfully.")
        return final_df


# =====================================================
# Example usage (if run directly)
# =====================================================
if __name__ == "__main__":
    from extract import DataExtractor

    print("🚀 Starting ETL transformation for business datasets...")

    products_extractor = DataExtractor(csv_path="../data/products.csv")
    customers_extractor = DataExtractor(csv_path="../data/customers.csv")
    organizations_extractor = DataExtractor(csv_path="../data/organizations.csv")

    products = products_extractor.extract_all_csv()
    customers = customers_extractor.extract_all_csv()
    organizations = organizations_extractor.extract_all_csv()

    transformer = DataTransformer()
    transformed_data = transformer.transform_all(products, customers, organizations)

    print("\n✅ All datasets transformed successfully.")
    print(transformed_data.head())
