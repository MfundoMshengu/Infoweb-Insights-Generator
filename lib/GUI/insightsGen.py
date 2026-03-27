# processor.py
import pandas as pd
import time
import os

def run_heavy_task(file_path, stop_event):
    """
    file_path: Path to the Excel file selected in the UI.
    stop_event: The thread signal to check for cancellation.
    """
    try:
        print(f"--- Loading File: {os.path.basename(file_path)} ---")
        
        # 1. READ THE EXCEL FILE
        # Using pandas to load the data into a DataFrame
        df = pd.read_excel(file_path)
        
        # Get basic info for the log
        row_count = len(df)
        print(f"File loaded successfully. Total rows: {row_count}")

        # 2. SIMULATE PROCESSING ROWS
        # We loop through the data so we can check the 'stop_event' regularly
        for index, row in df.iterrows():
            
            # CRITICAL: Check if the user clicked 'Cancel' in the UI
            if stop_event.is_set():
                print("!!! Processing aborted by user !!!")
                return None # Exit early

            # --- YOUR CUSTOM LOGIC HERE ---
            # Example: Accessing data from a specific column
            # value = row['Column_Name'] 
            
            # Simulating work per row (adjust or remove sleep for real speed)
            time.sleep(0.05) 
            
            # Print progress every 50 rows to avoid console clutter
            if index % 50 == 0:
                print(f"Processing row {index} of {row_count}...")

        print("--- All rows processed successfully ---")
        return df # Return the modified data if needed

    except Exception as e:
        print(f"Error during processing: {e}")
        return None