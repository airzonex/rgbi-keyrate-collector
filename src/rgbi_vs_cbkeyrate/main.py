import os
import argparse
from pathlib import Path
#import sys
from rgbi_vs_cbkeyrate.data_loader import process_rgbi, process_cbkeyrate, merge_rgbi_keyrate

RGBI_FILE_NAME = "rgbi.csv"
RGBI_URL = "https://iss.moex.com/iss/history/engines/stock/markets/index/securities/RGBI.json?from=2014-01-01"

CBKEYRATE_FILE_NAME = "cbkeyrate.csv"
CBKEYRATE_URL = (
    "https://www.cbr.ru/hd_base/KeyRate/"
    "?UniDbQuery.Posted=True"
    "&UniDbQuery.From=01.01.2014"
#    "&UniDbQuery.To=25.12.2025"
)

MERGED_FILE_NAME = "rgbi_cbkeyrate.csv"

def run():
    parser = argparse.ArgumentParser(description="Data loading CLI for RGBI and Key Rate")
    parser.add_argument(
        "-o",
        "--output_path",
        default=os.path.join(Path.home(), "rgbi_keyrate"),
        type=str,
        help="Root directory for data file"
    )
    parser.add_argument(
        "-k",
        "--keep_tmpfiles",
        action="store_true",
        help="Keep temporary files or not"
    )
    args = parser.parse_args()
    # if args.output_path is None:
    #     target_path = Path.home()
    #     target_path = os.path.join(target_path, "rgbi_keyrate")
    # else:
    target_path = os.path.abspath(args.output_path)
    keep_tmpfiles = args.keep_tmpfiles

    print('--- Start data pipe ---')

    # 1. Определяем путь к текущему файлу (src/rgbi_vs_cbkeyrate/main.py)
    #curr_file_path = os.path.abspath(__file__)

    # 2. Идем на два уровня вверх, чтобы попасть в корень проекта
    #package_dir = os.path.dirname(curr_file_path)
    #src_dir = os.path.dirname(package_dir)
    #proj_root = os.path.dirname(src_dir)

    # 3. Создаем путь к папке data в пути, переданном пользователем
    data_dir = os.path.join(target_path, "data")

    # 4. Автоматическое создание каталога data
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"Created directory: {data_dir}")
    
    # Processing RGBI
    rgbi_file_name = os.path.join(data_dir, RGBI_FILE_NAME)

    rgbi_success, rgbi_message = process_rgbi(RGBI_URL, rgbi_file_name)

    if rgbi_success:
        print(f"Success: {rgbi_message}")
        print(f"File saved at: {rgbi_file_name}")
    else:
        print(f"Error: {rgbi_message}")

    # Processing CBR key rate
    keyrate_file_name = os.path.join(data_dir, CBKEYRATE_FILE_NAME)

    keyrate_success, keyrate_message = process_cbkeyrate(CBKEYRATE_URL, keyrate_file_name)

    if keyrate_success:
        print(f"Success: {keyrate_message}")
        print(f"File saved at: {keyrate_file_name}")
    else:
        print(f"Error: {keyrate_message}")

    # Merging rgbi and cbkeyrate files
    merged_file_name = os.path.join(data_dir, MERGED_FILE_NAME)

    merge_success, merge_message = merge_rgbi_keyrate(rgbi_file_name, keyrate_file_name, merged_file_name)

    if merge_success:
        print(f"Success: {merge_message}")
        print(f"File saved at: {merged_file_name}")
    else:
        print(f"Error: {merge_message}")

    if not keep_tmpfiles:
        # Deleting temp files
        try:
            if os.path.exists(rgbi_file_name):
                os.remove(rgbi_file_name)
                print("Temporary RGBI file removed")
        except Exception as e:
            print(f"Error while deleting RGBI file: {e}")
        
        try:
            if os.path.exists(keyrate_file_name):
                os.remove(keyrate_file_name)
                print("Temporary CBKEYRATE file removed")
        except Exception as e:
            print(f"Error while removing CBKEYRATE file: {e}")

if __name__ == "__main__":
    run()