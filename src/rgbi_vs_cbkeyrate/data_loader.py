import requests
import pandas as pd
import os
from bs4 import BeautifulSoup

def fetch_rgbi(base_url, file_name):
    """
    Downloads RGBI history and saves it to CSV
    Returns: (bool, str) -> (Success, Message/Error)
    """
    # Removing old file before start
    try:
        if os.path.exists(file_name):
            os.remove(file_name)
    except Exception as e:
        return False, f"Unable to remove old file: {e}"

    start = 0

    try:
        while True:
            fetch_url = f"{base_url}&start={start}"
            res = requests.get(fetch_url)
            res.raise_for_status() # Check HTTP errors (404, 500 etc.)

            data = res.json()

            # Check if there is data
            if 'history' not in data or 'data' not in data['history']:
                raise KeyError("API response is missing expected 'history' or 'data' keys.")

            history_data = data['history']['data']
            columns = data['history']['columns']

            if not history_data:
                break

            df = pd.DataFrame(data=history_data, columns=columns)
            df_final = df[['SECID', 'TRADEDATE', 'CLOSE']]
            
            # Check if file exists
            file_exists = os.path.isfile(file_name) and os.path.getsize(file_name) > 0
            
            df_final.to_csv(file_name,
                            mode='a',
                            index=False,
                            header=not file_exists,
                            encoding='utf-8-sig')
            cnt = len(df_final)
            start += cnt

            # If exchange return less than 100 rows, it was the last chunk of data
            if cnt < 100:
                break
        
        return True, f"Successfully loaded and saved to {file_name}"
    
    except requests.exceptions.RequestException as e:
        return False, f"Net error while API request: {e}"
    except KeyError as e:
        return False, f"Error in API data structure (missing field {e})"
    except Exception as e:
        return False, f"Unexpected error: {e}"

def transform_rgbi(file_name):
    try:

        # Check for file existence
        if not os.path.exists(file_name) or os.path.getsize(file_name) == 0:
            return False, "File not exists or empty"

        df = pd.read_csv(file_name)
        df['TRADEDATE'] = pd.to_datetime(df['TRADEDATE'])
        
        # Remove duplicate dates if any (critical for reindex)
        df = df.drop_duplicates(subset='TRADEDATE')

        actual_first_date = df['TRADEDATE'].min()
        first_date = actual_first_date.replace(day=1)

        last_date = df['TRADEDATE'].max()

        df.set_index('TRADEDATE', inplace=True)

        full_date_range = pd.date_range(start=first_date, end=last_date, freq='D')
        df_reindexed = df.reindex(full_date_range)
        df_reindexed['SECID'] = df_reindexed['SECID'].fillna('RGBI')
        # пустые промежутки заполним forward fill, при этом первые строки будут NaN 
        # первые строки заполним back fill
        df_reindexed['CLOSE'] = df_reindexed['CLOSE'].ffill().bfill()

        df_final = df_reindexed.reset_index().rename(columns={'index': 'TRADEDATE'})
        df_final.to_csv(file_name, index=False, encoding='utf-8-sig')

        return True, "Successful transforming of data"

    except Exception as e:
        return False, f"Error while transforming data: {e}"
    
def process_rgbi(url, file_name):
    """
    Orchestrates the download and transformation of RGBI data
    
    Returns (bool, str) -> Sucess status, message
    """
    print(f"Fetching data from MOEX...")
    fetch_success, fetch_message = fetch_rgbi(url, file_name)

    if not fetch_success:
        return False, f"Download stage failed: {fetch_message}"
    
    print(f"Data fetched. Starting transformation...")
    transform_success, transform_message = transform_rgbi(file_name)

    if not transform_success:
        return False, f"Transform stage failed: {transform_message}"
    
    return True, "RGBI data successfully processed (loaded and tranformed)"

def process_cbkeyrate(url, file_name):
    try:
        print("Fetching data from CBR...")

        try:
            if os.path.exists(file_name):
                os.remove(file_name)
        except Exception as e:
            return False, f"Unable to remove old file: {e}"

        res = requests.get(url, timeout=10)
        res.raise_for_status()
        res.encoding = 'utf-8'

        soup = BeautifulSoup(res.text, "html.parser")
        table = soup.find("table")

        if not table:
            return False, "Table not found on CBR page"

        rows = soup.find_all("tr")[1:]

        data = []
        for row in rows:
            cols = [c.text.strip() for c in row.find_all("td")]
            if len(cols) >= 2:
                data.append(cols[:2])
        
        if not data:
            return False, "Table is empty or has an invalid format"

        df = pd.DataFrame(data, columns=["Date", "Key Rate"])
        df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
        df["Key Rate"] = (
            df["Key Rate"]
            .str.replace("%", "")
            .str.replace(",", ".")
            .astype(float)
        )
    
        df = df.drop_duplicates(subset=["Date"], keep='last')
        df = df.sort_values("Date").reset_index(drop=True)

        first_date = df.iloc[0]["Date"]
        first_date = first_date.replace(day=1).strftime("%Y-%m-%d")

        last_date = df.iloc[-1]["Date"]

        full_date_range = pd.date_range(start=first_date, end=last_date, freq="D")
        df.set_index("Date", inplace=True)
        df_reindexed = df.reindex(full_date_range)

        df_reindexed["Key Rate"] = df_reindexed["Key Rate"].ffill().bfill()

        df_final = df_reindexed.reset_index().rename(columns={"index": "Date"})
        df_final.to_csv(file_name, index=False, encoding="utf-8-sig")

        return True, f"CBR key rate data successfully processed (loaded and transformed): {len(df_final)} rows loaded"

    except requests.exceptions.RequestException as e:
        return False, f"Net error while requesting CBR: {e}"
    except Exception as e:
        return False, f"Error while processing CBR rate: {e}"
    
def merge_rgbi_keyrate(rgbi_file, cbkeyrate_file, merged_file):
    #rgbi_file = "../data/rgbi.csv"
    #cbkeyrate_file = "../data/cbkeyrate.csv"
    #merged_file = "../data/rgbi_cbkeyrate.csv"

    try:
        print("Merging RGBI and CBKEYRATE files...")

        try:
            if os.path.exists(merged_file):
                os.remove(merged_file)
        except Exception as e:
            return False, f"Unable to remove file: {e}"

        df_rgbi = pd.read_csv(rgbi_file, encoding="utf-8-sig")
        df_cbkeyrate = pd.read_csv(cbkeyrate_file, encoding="utf-8-sig")

        df_merged = df_rgbi.merge(
            df_cbkeyrate,
            left_on="TRADEDATE",
            right_on="Date",
            how="inner"
        )

        df_merged["Date"] = pd.to_datetime(df_merged["Date"])
        df_merged.set_index("Date", inplace=True)
        df_merged = df_merged.drop(["TRADEDATE", "SECID"], axis=1)
        df_merged = df_merged.rename(columns={"CLOSE": "rgbi", "Key Rate": "cbkeyrate"})
        df_merged.to_csv(merged_file, encoding="utf-8-sig")

        return True, f"RGBI and CBKEYRATE files successfully merged: {len(df_merged)} lines in result file"

    except Exception as e:
        return False, f"Error while merging rgbi and cbkeyrate files: {e}"