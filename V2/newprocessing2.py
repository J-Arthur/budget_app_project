#this contains all the functions to be called by "main"
#for processing new data.
import pandas as pd
import sqlite3
import csv
from datetime import datetime
from collections import defaultdict
import re
from tkinter import Toplevel, StringVar, Entry, Button, messagebox, ttk, filedialog, Frame, Label, Scrollbar, Canvas
import tkinter as tk
from datetime import datetime, date
from fundamentals import bind_mousewheel

#opens the Windowsfile selection option.
def open_file(root):
    filepath = filedialog.askopenfilename(
        title="Choose a file",
        filetypes=(("CSV files", "*.csv"), ("All files", "*.*"))
    )
    if not filepath:
        return
    with open(filepath, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        data = list(reader)  # Read all rows into a list
        display_column_mapping_ui(root, data)
    if not data:  # If the CSV is empty, show an error message
        messagebox.showerror("Error", "The selected file is empty.")
        return
    
# Takes in CSV and displays + prompts for column names. 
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
 
#Creates a new window with the mapped columns.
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

#Same display function as above, for the processed data.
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

#Converts the list and column dict to a pandas dataframe and formats it for processing.
#adds columns needed to match db.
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
    #check if transsaction date is correct. Extract from description if needed.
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
    
    #remove specific text sequences from the description
    def remove_sequences(processed_description):
        #define the sequences to remove
        sequences_to_remove = ['xx', 'valuedate', 'aus', 'au', 'card']
        #for each instance of processed_description, replace any of the sequences with a space 
        for sequence in sequences_to_remove:
            processed_description = processed_description.replace(sequence, '')
        return processed_description
    
    #adding new columns and formatting data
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

# Categorisation. 
def function_B(df, row_idx, db_path="your_database.db"):
    # Connect to DB and fetch lookup tables
    conn = sqlite3.connect(db_path)
    sectors_df = pd.read_sql_query("SELECT id, sector_name FROM sectors", conn)
    categories_df = pd.read_sql_query("SELECT id, category_name, sector_id FROM categories", conn)
    subcategories_df = pd.read_sql_query("SELECT id, subcategory_name, category_id FROM subcategories", conn)
    conn.close()

    # Tkinter window
    window = tk.Toplevel()
    window.title("Manual Categorization Required")

    # Get the row being worked on
    row = df.loc[row_idx]

    # Show the row
    tk.Label(window, text=f"Unmatched Transaction:\n{row}", justify='left', font=('Arial', 10)).pack(pady=10)

    # Dropdown variables
    selected_sector = tk.StringVar()
    selected_category = tk.StringVar()
    selected_subcategory = tk.StringVar()

    # Sector dropdown
    tk.Label(window, text="Sector").pack()
    sector_dropdown = ttk.Combobox(window, textvariable=selected_sector, state="readonly")
    sector_dropdown['values'] = sectors_df['sector_name'].tolist()
    sector_dropdown.pack(pady=5)

    # Category dropdown
    tk.Label(window, text="Category").pack()
    category_dropdown = ttk.Combobox(window, textvariable=selected_category, state="readonly")
    category_dropdown.pack(pady=5)

    # Subcategory dropdown
    tk.Label(window, text="Subcategory").pack()
    subcategory_dropdown = ttk.Combobox(window, textvariable=selected_subcategory, state="readonly")
    subcategory_dropdown.pack(pady=5)

    # Update category options when sector changes
    def update_categories(event):
        selected = selected_sector.get()
        sector_id = sectors_df.loc[sectors_df['sector_name'] == selected, 'id'].values[0]
        cat_options = categories_df[categories_df['sector_id'] == sector_id]['category_name'].tolist()
        category_dropdown['values'] = cat_options
        selected_category.set('')
        selected_subcategory.set('')
        subcategory_dropdown['values'] = []

    # Update subcategory options when category changes
    def update_subcategories(event):
        selected = selected_category.get()
        category_id = categories_df.loc[categories_df['category_name'] == selected, 'id'].values[0]
        subcat_options = subcategories_df[subcategories_df['category_id'] == category_id]['subcategory_name'].tolist()
        subcategory_dropdown['values'] = subcat_options
        selected_subcategory.set('')

    sector_dropdown.bind("<<ComboboxSelected>>", update_categories)
    category_dropdown.bind("<<ComboboxSelected>>", update_subcategories)

    # Confirm button logic
    def confirm_selection():
        selected_subcat = selected_subcategory.get()
        if selected_subcat:
            subcat_id = subcategories_df.loc[subcategories_df['subcategory_name'] == selected_subcat, 'id'].values[0]
            df.at[row_idx, 'sub_category'] = subcat_id
        window.destroy()

    tk.Button(window, text="Confirm", command=confirm_selection).pack(pady=10)

    window.mainloop()
#The first function will compare the processed description to the sub_category table and return the sub_category id.
def compare_and_assign_subcategory(df: pd.DataFrame, col_name: str, db_path: str, function_A, function_B) -> pd.DataFrame:
    """
    Compare df[col_name] to 'description' in SQLite view description_summary.
    - If single match: assign sub_category_id to df['sub_category']
    - If no match: call function_A(row)
    - If multiple matches: call function_B(row, matches_df)
    
    Args:
        df (pd.DataFrame): DataFrame with a column to match
        col_name (str): column name in df to match against 'description'
        db_path (str): SQLite DB path
        function_A (callable): called on rows with no matches: function_A(row)
        function_B (callable): called on rows with multiple matches: function_B(row, matches_df)
    
    Returns:
        pd.DataFrame: original df with updated 'sub_category' column
    """
    conn = sqlite3.connect(db_path)
    
    # Read entire view into a DataFrame for fast filtering
    query = "SELECT description, sub_category_id FROM description_summary"
    desc_summary_df = pd.read_sql_query(query, conn)
    conn.close()
    
    
    for idx, row in df.iterrows():
        val = row[col_name]
        
        # Find all matches in the view
        matches = desc_summary_df[desc_summary_df['description'] == val]
        
        if len(matches) == 1:
            # Single match: assign sub_category_id
            df.at[idx, 'sub_category'] = matches.iloc[0]['sub_category_id']
        
        elif len(matches) == 0:
            # No match: call function_A
            function_A(row)
        
        else:
            # Multiple matches: call function_B
            function_B(row, matches)
    
    return df