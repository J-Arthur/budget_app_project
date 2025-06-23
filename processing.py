#this file will contain all the categorisation and data processing functions

import pandas as pd
import sqlite3
import csv
from datetime import datetime
from collections import defaultdict
import re
from tkinter import Toplevel, StringVar, Entry, Button, messagebox, ttk, filedialog, Frame, Label, Scrollbar, Canvas
import tkinter as tk
from datetime import datetime, date
from V2.fundamentals import bind_mousewheel
#this new function is currently a test for an auto guesser. Its not working properly at the moment.
def auto_assign_columns(data: list) -> dict:
    df = pd.DataFrame(data[:2])  # Use only the first 2 rows, no headers assumed

    col_roles = {}

    for col in df.columns:
        series = df[col].astype(str).str.replace(',', '').str.strip()

        # --- Attempt numeric parsing for Amount/Balance ---
        values = pd.to_numeric(series, errors='coerce')
        if values.notna().all():
            val0, val1 = values.iloc[0], values.iloc[1]
            change = val1 - val0
            # Normalize signs (e.g. -100 as amount)
            if abs(change) == abs(val0):
                if val1 > val0:
                    col_roles['Balance'] = col
                    col_roles['Amount'] = col_roles.get('Amount', None)
                elif val1 < val0:
                    col_roles['Amount'] = col
                    col_roles['Balance'] = col_roles.get('Balance', None)

        # --- Detect date format ---
        if series.str.contains(r"\d{2,4}[-/]\d{1,2}[-/]\d{1,2}").any():
            col_roles['Date'] = col

        # --- Detect description (as fallback) ---
        if 'Description' not in col_roles:
            if series.map(lambda x: bool(re.search(r"[A-Za-z]+", str(x)))).any():
                col_roles['Description'] = col

    return col_roles
   
#this will determine what order the columns of the csv are in, assign the correct names.
# Function to create a new window for mapping CSV columns to specific roles
def display_column_mapping_ui(root,data):
    window = Toplevel(root)  # Create a new window
    window.title("Map CSV Columns")
    window.geometry("1000x600")  # Set window size

    options = ["date", "amount", "description", "balance"]  # Predefined column role options
    selected_types = [StringVar() for _ in data[0]]  # Create a StringVar for each column to track dropdown selection

    # Create dropdowns above each column to allow role assignment
    for idx, var in enumerate(selected_types):
        dropdown = ttk.Combobox(window, textvariable=var, values=options, state="readonly")
        dropdown.grid(row=0, column=idx, padx=5, pady=5)  # Place dropdown in grid

    # Show a preview of the first 20 rows of CSV data as a table
    for row_idx, row in enumerate(data[:20], start=1):
        for col_idx, val in enumerate(row):
            entry = Entry(window, width=15)  # Create an entry widget for each cell
            entry.grid(row=row_idx, column=col_idx, padx=1, pady=1)  # Position the entry widget
            entry.insert(0, val)  # Insert cell data
            entry.config(state='readonly')  # Make the cell read-only

    # Function to validate that each column has a role assigned before continuing
    def validate_and_continue():
        selections = [var.get() for var in selected_types]  # Get selected role for each column
        if "" in selections:  # If any dropdown is not selected, warn the user
            messagebox.showwarning("Incomplete", "Please assign all column roles before continuing.")
            return
        
        if len(set(selections)) != len(selections):
            messagebox.showwarning("Duplicate Assignment", "Each column role must be unique.")
            return

        column_mapping = {role: index for index, role in enumerate(selections)}  # Create mapping dictionary
        window.destroy()  # Close the mapping window
        messagebox.showinfo("Confirmed", f"Mapping: {selections}")  # Display the selected mapping
        # Here you can add logic to process the CSV using the provided column mapping
        show_mapped_columns(data, column_mapping)

        for row in data:
            date = row[column_mapping.get("date")]
            amount = row[column_mapping.get("amount")]
            description = row[column_mapping.get("description")]
            balance = row[column_mapping.get("balance")]
            print(date, amount, description, balance)
    

    # Add a continue button to finalize mapping
    continue_btn = Button(window, text="Continue", command=validate_and_continue)
    continue_btn.grid(row=21, column=0, columnspan=len(data[0]), pady=10)  # Span across all columns
 
# Function to display column mappings in a new screen
def show_mapped_columns(data, column_mapping):
    # Create a new window
    new_window = Toplevel()
    new_window.title("Mapped CSV Data with Headers")

    # Create a frame for the labels and scrollable area
    frame = tk.Frame(new_window)
    frame.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)

    # Create a canvas for scrollable area
    canvas = tk.Canvas(frame)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    bind_mousewheel(canvas, canvas)  # Bind mouse wheel for scrolling
    # Create a scrollbar for the canvas
    scrollbar = Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side=tk.RIGHT, fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)

    # Create a new frame inside the canvas for displaying the table
    label_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=label_frame, anchor="nw")

    # Get the headers based on the column mapping
    headers = list(column_mapping.keys())  # The new column names

    # Calculate the maximum length for each column to adjust widths
    column_widths = [max(len(str(row[column_mapping[header]])) for row in data) for header in headers]

    # Add the column headers (mapped names) as the first row
    for col_idx, header in enumerate(headers):
        label = tk.Label(label_frame, text=header, font=("Arial", 10, "bold"))
        label.grid(row=0, column=col_idx, padx=5, pady=5)

    # Add the rest of the CSV data as rows based on the column mapping
    for row_idx, row in enumerate(data, start=1):
        for col_idx, header in enumerate(headers):
            # Get the index of the column role from the mapping
            col_index = column_mapping[header]
            val = row[col_index]
            
            # Adjust the column width based on the maximum length of the entries in that column
            width = column_widths[col_idx] + 2  # Add some padding to the width
            entry = Entry(label_frame, width=width)  # Create an entry widget for each cell
            entry.grid(row=row_idx, column=col_idx, padx=1, pady=1)  # Position the entry widget
            entry.insert(0, val)  # Insert cell data
            entry.config(state='readonly')  # Make the cell read-only

   # Update canvas size and scroll region
    label_frame.update_idletasks()
    canvas_width = label_frame.winfo_reqwidth()
    canvas.config(width=canvas_width)
    canvas.config(scrollregion=canvas.bbox("all"))

    # Add a button for the user to proceed
    continue_button = Button(new_window, text="Continue to Processing", command=lambda: format_csv(data, column_mapping))
    continue_button.pack(pady=10)

#Show the processed dataframe, same as the above function but with a different data type. 
def show_dataframe(df):
    # Create a new window
    new_window = Toplevel()
    new_window.title("Processed DataFrame")

    # Frame for the canvas and scrollbar
    frame = tk.Frame(new_window)
    frame.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)

    # Scrollable canvas
    canvas = tk.Canvas(frame)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    bind_mousewheel(canvas, canvas)  # Bind mouse wheel for scrolling

    scrollbar = Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side=tk.RIGHT, fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)

    # Frame inside the canvas to hold the grid
    label_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=label_frame, anchor="nw")

    # Get column headers
    headers = list(df.columns)

    # Determine column widths based on max string length per column
    column_widths = [max(df[col].astype(str).map(len).max(), len(col)) for col in df.columns]

    # Display headers
    for col_idx, header in enumerate(headers):
        label = tk.Label(label_frame, text=header, font=("Arial", 10, "bold"))
        label.grid(row=0, column=col_idx, padx=5, pady=5)

    # Display data cells
    for row_idx, row in enumerate(df.itertuples(index=False), start=1):
        for col_idx, value in enumerate(row):
            width = column_widths[col_idx] + 2
            entry = Entry(label_frame, width=width)
            entry.grid(row=row_idx, column=col_idx, padx=1, pady=1)
            entry.insert(0, "" if pd.isna(value) else str(value))
            entry.config(state='readonly')

    # Update scroll region
    label_frame.update_idletasks()
    canvas.config(scrollregion=canvas.bbox("all"))

    # Continue button
    continue_button = Button(new_window, text="Continue", command=new_window.destroy)
    continue_button.pack(pady=10)

    # Resize window to fit content
    label_frame.update_idletasks()
    canvas_width = label_frame.winfo_reqwidth()
    canvas.config(width=canvas_width)
    canvas.config(scrollregion=canvas.bbox("all"))

#This function will add all the relevant columns to the df and process the description column for categorisation
def format_csv(data: list, column_mapping: dict) -> pd.DataFrame:
    today = date.today()
    # Create a new DataFrame with the mapped columns
    def create_mapped_dataframe(data: list, column_mapping: dict) -> pd.DataFrame:
    # Reconstruct rows using the mapping
        remapped_data = []
        for row in data:
            new_row = {header: row[idx] for header, idx in column_mapping.items()}
            remapped_data.append(new_row)

    # Create DataFrame from remapped data
        new_transactions = pd.DataFrame(remapped_data)
        return new_transactions

    def update_transaction_date(new_transactions):
        #This function searches the description for a date in case of a delayed transaction.
        def extract_date(description):
            #take the last 10 characters of the description
            potential_date = description[-10:]
            #try to convert the last 10 characters to a date
            try:
                new_date = datetime.strptime(potential_date, '%d/%m/%Y')
                return new_date
            #if it fails, return None
            except ValueError:
                return None

        # Apply the extract_date function to each row in the DataFrame and add a new column to hold returned data
        new_transactions['new_date'] = new_transactions['description'].apply(extract_date)
        
        # Update the date column with the new_date where new_date is not null. If it is null, keep the original date
        new_transactions['date'] = new_transactions['date'].where(new_transactions['new_date'].isnull(), new_transactions['new_date'])
        # Drop the temporary new_date column
        new_transactions.drop(columns=['new_date'], inplace=True)
        
        return new_transactions
   
    def remove_sequences(processed_description):
        #define the sequences to remove
        sequences_to_remove = ['xx', 'valuedate', 'aus', 'au', 'card']
        #for each instance of processed_description, replace any of the sequences with a space 
        for sequence in sequences_to_remove:
            processed_description = processed_description.replace(sequence, '')
        return processed_description
        
    #create the mapped df. Print for debug.
    new_transactions = create_mapped_dataframe(data, column_mapping)
    print(new_transactions.head())
    #add the required additional columns to the df.
    new_transactions['processed_description'] = new_transactions['description'].str.lower()
    new_transactions['sub_category'] = None
    new_transactions['date_processed'] = today.isoformat()
    new_transactions['author'] = None
    print(new_transactions.head())
    #convert the date column to datetime format to allow for uploadin to the db 
    new_transactions['date'] = pd.to_datetime(new_transactions['date'], format='%d/%m/%Y')
    #update the date infor for accurate transaction dates. by running the date function. 
    new_transactions = update_transaction_date(new_transactions)
    #get the max length of the processed_description column for padding later
    max_len = new_transactions['processed_description'].str.len().fillna(50).max()
    if pd.isna(max_len):
        max_len = 50
    #replace any non-alphabetic characters with a space
    new_transactions['processed_description'] = new_transactions['processed_description'].str.replace('[^a-zA-Z]', '', regex=True)
    #remove unwanted words from the description using the remove_sequences function.
    new_transactions['processed_description'] = new_transactions['processed_description'].apply(remove_sequences)
    #pad the processed_description to the max length for comparison later
    new_transactions['processed_description'] = new_transactions['processed_description'].str.ljust(int(max_len), fillchar=' ')
    #convert all numbers to positive
    #new_transactions['amount'] = abs(new_transactions['amount'])
    print("Descriptions processed")
    show_dataframe(new_transactions)
    return new_transactions

# This function will be used to compare the processed_description with the list of stored
# processed_descriptions and subcategory combos. 
#If there is only one match, it will assign the subcategory to the transaction.
#if there are mutiple matches it will list them in order of occurance and allow the user to select the appropriate match. 

import sqlite3
import pandas as pd

def get_processed_description_stats():
    # Step 1: Connect to the database
    conn = sqlite3.connect('main.db')

    # Step 2: Read the relevant data
    query = """
        SELECT processed_description, sub_category 
        FROM main
    """
    df = pd.read_sql_query(query, conn)

    # Step 3: Group by both columns and count occurrences
    stats_df = (
        df.groupby(['processed_description', 'sub_category'])
        .size()
        .reset_index(name='occurrences')
    )

    conn.close()
    return stats_df

def auto_categorize_transactions(new_transactions, stats_df):
    for i, row in new_transactions.iterrows():
        desc = row['processed_description']

        # Filter stats_df for matches on processed_description
        matches = stats_df[stats_df['processed_description'] == desc]

        if len(matches) == 1:
            # Step 2: Exactly one match, assign subcategory
            subcat = matches.iloc[0]['subcategory']
            new_transactions.at[i, 'subcategory'] = subcat

        elif len(matches) == 0:
            # Step 3: No matches, call manual assignment
            new_transactions.at[i, 'subcategory'] = manually_assign(desc)

        else:
            # Step 4: Multiple matches found, require user input
            new_transactions.at[i, 'subcategory'] = multiple_matches(desc, matches)

    # Step 5: Display the updated DataFrame
    show_dataframe(new_transactions)
