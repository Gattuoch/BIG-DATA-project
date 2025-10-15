import pandas as pd

class DataExtractor:
    """Handles data extraction from CSV files."""

    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        print(f"📂 DataExtractor initialized for {csv_path}")

    def extract_all_csv(self) -> pd.DataFrame:
        """Extract the entire CSV into a DataFrame."""
        try:
            df = pd.read_csv(self.csv_path, low_memory=False)
            print(f"✅ Extracted full CSV with {len(df)} rows and {len(df.columns)} columns.")
            return df
        except Exception as e:
            print(f"❌ Failed to extract data: {e}")
            return pd.DataFrame()
