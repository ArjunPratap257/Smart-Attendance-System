import csv
import gspread
from google.oauth2.service_account import Credentials

csv_file_path = "attendance.csv"

scopes = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_file("credentials.json", scopes=scopes)
client = gspread.authorize(creds)
sheet_id = "1ImPsOSiLsSMGELNCaxtboAKb1qSCRS_4Ahseo1flI_8"
workbook = client.open_by_key(sheet_id)
sheet = workbook.sheet1

def sync_to_sheets():
    with open(csv_file_path, "r", newline="") as f:
        rows = list(csv.reader(f))
        if not rows:
            print("(Empty CSV)")
            return
        unsynced = []
        for row in rows:
            if len(row) >= 4 and row[3] == "no":
                unsynced.append(row)
        if not unsynced:
            print("(All synced)")
            return
        sheet.append_rows([row[:3] for row in unsynced])
        for row in rows:
            if row in unsynced:
                row[3] = "yes"
        with open(csv_file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(rows)
        print(f"Synced {len(unsynced)} rows to sheets.")

if __name__ == "__main__":
    sync_to_sheets()