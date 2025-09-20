import os
import pandas as pd
from utils.data_standardizer import DataStandardizer
from utils.supabase_service import SupabaseService
from dotenv import load_dotenv
load_dotenv()

# Map tickers to their CSV filenames
TICKER_FILES = {
    'AAPL': 'AAPL.csv',
    'MSFT': 'MSFT.csv',  # Now converted from Excel
    'GOOGL': 'Google.csv',  # Now converted from Excel
    'TSLA': None,  # Add the correct filename if available
    'NVDA': 'Nividia.csv',
    'AMZN': 'Amazon.csv',  # Now converted from Excel
}

DATASETS_DIR = 'Datasets'

def main():
    standardizer = DataStandardizer()
    supabase = SupabaseService()
    if not supabase.is_enabled():
        raise Exception("Supabase not enabled or credentials missing.")

    for ticker, filename in TICKER_FILES.items():
        if not filename:
            print(f"[SKIP] No file for ticker {ticker}")
            continue
        filepath = os.path.join(DATASETS_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[SKIP] File not found: {filepath}")
            continue
        print(f"[INFO] Processing {ticker} from {filepath}")
        df = pd.read_csv(filepath)
        
        # Enhanced validation
        try:
            df = standardizer.standardize_dataframe(df, source_format='csv_generic')
            if df.empty:
                print(f"[ERROR] {ticker}: Standardization resulted in empty dataframe")
                continue
        except Exception as e:
            print(f"[ERROR] {ticker}: Standardization failed - {e}")
            continue
        
        for _, row in df.iterrows():
            try:
                data = {
                    "ticker": ticker,
                    "date": row["Date"].date().isoformat() if hasattr(row["Date"], 'date') else str(row["Date"]),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"])
                }
                supabase.client.table("stocks").upsert(data, on_conflict="ticker,date").execute()
            except Exception as e:
                print(f"[ERROR] Failed to insert row for {ticker} on {row['Date']}: {e}")
        print(f"[DONE] Uploaded {ticker}")

if __name__ == "__main__":
    main() 