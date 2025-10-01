import google.generativeai as genai
import gspread
import os
import csv
import io
from dotenv import load_dotenv

try:
    load_dotenv()
    API_KEY = os.getenv("GEMINI_API_KEY")
except Exception as e:
    print(f"Error: {e}")
    exit()

try:
    genai.configure(api_key = API_KEY)
    gc = gspread.oauth(
            credentials_filename="credentials.json",
            authorized_user_filename="authorized_user.json"
        )
    model = genai.GenerativeModel('gemini-2.5-flash')
    print("1. Configuration Successful")
except Exception as e:
    print(f"Error {e}")
    exit()

dataset = gc.open("Weather_dataset")
worksheet = dataset.sheet1

sheet_data = worksheet.get_all_values()

header = ", ".join(sheet_data[0])
rows = [", ".join(row) for row in sheet_data[1:]]

prompt = f"""
Given the following data about the average temperature in Chennai for the past 10 years:
Columns are: {header}
Historical Data:
{rows}

Generate a plausible, hypothetical table of projected average temperatures for the next 10 years in Chennai, assuming historical trends continue.
The columns MUST be 'Year' and 'Temperature'.
Please format the entire output ONLY as a simple CSV with no extra text or explanation before or after it.
"""

response = model.generate_content(prompt)
generated_text = response.text

print("2. Text Generated")

cleaned_text = generated_text.strip().replace('`', '').replace('csv\n', '')

try:
    csv_reader = csv.reader(io.StringIO(cleaned_text))
    data_to_write = []
    for i, row in enumerate(csv_reader):
        if not row:
            continue
        if i == 0:
            data_to_write.append(row)
            continue
        
        year = row[0].strip()
        temperature = row[1].replace('°C', '').strip() 
        
        data_to_write.append([year, temperature])

    if not data_to_write:
        raise("Empty output")
    
    print("3. Data Extracted")
except Exception as e:
    print(f"Error {e}")
    exit()

try:
    sheet_title = "Weather_prediction_output"

    spreadsheet = gc.create(sheet_title)
    email = os.getenv("MY_EMAIL")
            
    worksheet = spreadsheet.sheet1

    worksheet.update(data_to_write)
    print("Data successfully written to the worksheet.")
    
    print("\n--- SUCCESS! ---")
    print(f"View your new Google Sheet here: {spreadsheet.url}")

except Exception as e:
    print(f"Error {e}")
    exit()
