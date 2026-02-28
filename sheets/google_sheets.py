import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from utils.time_utils import format_time

def push_attendance(working_periods,
                    working_time,
                    total_time):

    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = Credentials.from_service_account_file(
        "credentials.json",
        scopes=scope
    )

    client = gspread.authorize(creds)
    spreadsheet = client.open("Industrial Attendance Sheet")
    
    # ===== SHEET 1: Attendance Summary =====
    try:
        summary_sheet = spreadsheet.worksheet("Attendance Summary")
        summary_sheet.clear()
    except gspread.exceptions.WorksheetNotFound:
        summary_sheet = spreadsheet.add_worksheet(title="Attendance Summary", rows=100, cols=6)
    
    summary_sheet.append_row([
        "Att. Date",
        "In Time",
        "Out Time",
        "Work Duration",
        "Idle Duration",
        "Status"
    ])

    att_date = datetime.now().strftime("%d-%b-%Y")

    if working_periods:
        first_in = working_periods[0][0]
        last_out = working_periods[-1][1]
    else:
        first_in = 0
        last_out = 0

    idle_duration = total_time - working_time
    status = "Present" if working_time > 0 else "Absent"

    summary_sheet.append_row([
        att_date,
        format_time(first_in),
        format_time(last_out),
        format_time(working_time),
        format_time(idle_duration),
        status
    ])
    
    # ===== SHEET 2: Punch Records =====
    try:
        punch_sheet = spreadsheet.worksheet("Punch Records")
        punch_sheet.clear()
    except gspread.exceptions.WorksheetNotFound:
        punch_sheet = spreadsheet.add_worksheet(title="Punch Records", rows=200, cols=3)
    
    punch_sheet.append_row([
        "Date",
        "Time",
        "Type"
    ])
    
    for start, end, _ in working_periods:
        punch_sheet.append_row([
            att_date,
            format_time(start),
            "IN"
        ])
        punch_sheet.append_row([
            att_date,
            format_time(end),
            "OUT"
        ])