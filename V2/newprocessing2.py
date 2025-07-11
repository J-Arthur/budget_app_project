#this contains all the functions to be called by "main"
#for processing new data.
#from curses import window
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

## OPEN AND PREPARE FILE ##
## CSV IN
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
##CREATE ACCOUNT IF NONE##
def create_account(parent_window):
    """
    Opens a modal window to create a new account and save it to the database.
    """
    window = Toplevel(parent_window)
    window.transient(parent_window)
    window.title("Create New Account")
    window.geometry("400x200")

    # Center the window relative to the parent
    window.update_idletasks()
    parent_x = parent_window.winfo_x()
    parent_y = parent_window.winfo_y()
    parent_w = parent_window.winfo_width()
    parent_h = parent_window.winfo_height()
    w = 400
    h = 200
    x = parent_x + (parent_w // 2) - (w // 2)
    y = parent_y + (parent_h // 2) - (h // 2)
    window.geometry(f"{w}x{h}+{x}+{y}")

    # --- Widgets ---
    frame = Frame(window, padx=15, pady=15)
    frame.pack(fill="both", expand=True)

    Label(frame, text="Account Name:").grid(row=0, column=0, sticky="w", pady=5)
    name_var = tk.StringVar()
    name_entry = Entry(frame, textvariable=name_var, width=40)
    name_entry.grid(row=0, column=1, sticky="ew")
    name_entry.focus_set()

    Label(frame, text="Description:").grid(row=1, column=0, sticky="w", pady=5)
    desc_var = tk.StringVar()
    desc_entry = Entry(frame, textvariable=desc_var, width=40)
    desc_entry.grid(row=1, column=1, sticky="ew")

    frame.columnconfigure(1, weight=1)

    def save_account():
        name = name_var.get().strip()
        description = desc_var.get().strip()

        if not name:
            messagebox.showwarning("Input Error", "Account name cannot be empty.", parent=window)
            return

        try:
            conn = sqlite3.connect('main.db')
            cursor = conn.cursor()
            owner_id = 1  # Assuming owner_id is 1 for now
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute("INSERT INTO accounts (name, description, date_created, owner) VALUES (?, ?, ?, ?)",
                           (name, description, now, owner_id))
            conn.commit()
            conn.close()
            window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate Error", f"An account with the name '{name}' already exists.", parent=window)
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to create account: {e}", parent=window)

    Button(window, text="Save Account", command=save_account).pack(pady=10)
    window.grab_set()
    parent_window.wait_window(window)

##ASSIGN COLUMN NAMES AND ACCOUNT ##
## CONNECT TO DB, ADD COLUMN, ADD HEADERS   
# Takes in CSV and displays + prompts for column names. 
def display_column_mapping_ui(root,data):
    window = Toplevel(root)  # Create a new window
    window.transient(root) # Keep this window on top of the main one
    window.title("Map CSV Columns")
    window.geometry("1000x600")  # Set window size

    def fetch_accounts():
        """Fetches account names from the database."""
        try:
            conn = sqlite3.connect('main.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM accounts")
            accounts = cursor.fetchall()
            print(accounts)  # Debugging line to check fetched accounts
            conn.close()
            return accounts
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Could not fetch accounts: {e}", parent=window)
            return []

    accounts = fetch_accounts()
    print(accounts)  # Debugging line to check fetched accounts
    account_names = [name for (id,name) in accounts]

    if not account_names:
        if messagebox.askyesno("No Accounts Found", "No accounts are set up. Would you like to create one now?", parent=window):
            create_account(window)
            accounts = fetch_accounts()
            account_names = [name for (id,name) in accounts]
            if not account_names:
                window.destroy()
                return
        else:
            window.destroy()
            return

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

    # --- Frame for additional options like account selection ---
    extra_options_frame = Frame(window)
    extra_options_frame.grid(row=21, column=0, columnspan=len(data[0]), pady=10, sticky="w", padx=5)

    # Account selection dropdown
    Label(extra_options_frame, text="Assign to Account:").grid(row=0, column=0)
    selected_account = StringVar()
    account_dropdown = ttk.Combobox(extra_options_frame, textvariable=selected_account, values=account_names, state="readonly", width=30)
    account_dropdown.grid(row=0, column=1, padx=5)

    # Function to validate that each column has a role assigned before continuing
    def validate_and_continue():
        selections = [var.get() for var in selected_types]  # Get selected role for each column
        account_name = selected_account.get()

        if "" in selections:  # If any dropdown is not selected, warn the user
            messagebox.showwarning("Incomplete", "Please assign all column roles before continuing.")
            return
        
        if not account_name:
            messagebox.showwarning("Incomplete", "Please select an account for these transactions.")
            return

        if len(set(selections)) != len(selections):
            messagebox.showwarning("Duplicate Assignment", "Each column role must be unique.")
            return
        account_id = None
        for acc_id, acc_name in accounts:
            if acc_name == account_name:
                account_id = acc_id
                break
        column_mapping = {role: index for index, role in enumerate(selections)}  # Create mapping dictionary
        window.destroy()  # Close the mapping window
        # Here you can add logic to process the CSV using the provided column mapping
        show_mapped_columns(data, column_mapping, account_id)
    

    # Add a continue button to finalize mapping
    continue_btn = Button(window, text="Continue", command=validate_and_continue)
    continue_btn.grid(row=22, column=0, columnspan=len(data[0]), pady=10)  # Span across all columns

## DISPLAY VARIOUS POINTS IN PROCESSING ##
#Creates a new window with the mapped columns.
def show_mapped_columns(data, column_mapping, account_id):
    # Create a new window
    new_window = Toplevel()
    new_window.title("Mapped CSV Data with Headers")

    # Create a frame for the labels and scrollable area
    frame = tk.Frame(new_window)
    frame.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)

    # Create a canvas for scrollable area
    canvas = tk.Canvas(frame)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    bind_mousewheel(canvas)  # Bind mouse wheel for scrolling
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
    def proceed():
        new_window.destroy()
        format_csv(data, column_mapping, account_id)
    # Add a button for the user to proceed
    continue_button = Button(new_window, text="Continue to Processing", command=proceed)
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
    bind_mousewheel(canvas)  # Bind mouse wheel for scrolling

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
    def on_continue():
        new_window.destroy()
        compare_and_assign_subcategory(df, 'processed_description', db_path="main.db")
    continue_button = Button(new_window, text="Continue", command=on_continue)
    continue_button.pack(pady=10)

    # Resize window to fit content
    label_frame.update_idletasks()
    canvas_width = label_frame.winfo_reqwidth()
    canvas.config(width=canvas_width)
    canvas.config(scrollregion=canvas.bbox("all"))

def show_processed(df):
    # Create a new window
    new_window = Toplevel()
    new_window.title("Processed DataFrame")

    # Frame for the canvas and scrollbar
    frame = tk.Frame(new_window)
    frame.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)

    # Scrollable canvas
    canvas = tk.Canvas(frame)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    bind_mousewheel(canvas)  # Bind mouse wheel for scrolling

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
    def on_continue():
        new_window.destroy()
        #finalise_and_report(df, db_path="main.db")
    # This function will be called to finalise the data and report it.
    continue_button = Button(new_window, text="Continue", command=on_continue)
    continue_button.pack(pady=10)

    # Resize window to fit content
    label_frame.update_idletasks()
    canvas_width = label_frame.winfo_reqwidth()
    canvas.config(width=canvas_width)
    canvas.config(scrollregion=canvas.bbox("all"))

##FORMATING FOR CATEGORISATION##
## CSV --> DF, PULL VIEW DF, ADD COLUMNS,
## REMOVE SEQUENCES, PAD DESCRIPTION, CONVERT DATE
#Converts the list and column dict to a pandas dataframe and formats it for processing.
def format_csv(data: list, column_mapping: dict, account_id: int) -> pd.DataFrame:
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
    new_transactions['account'] = account_id #Add the new column with the selected account.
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

## CATEGORISATION ##
## NEW CATEGORY CREATION
#This is the create new category function. 
def add_new(db_path="main.db"):
    # Fetch data from DB
    conn = sqlite3.connect(db_path)
    lookup = {
        'sectors_df': pd.read_sql_query("SELECT id, name FROM sector", conn),
        'categories_df': pd.read_sql_query("SELECT id, name, sector FROM category", conn),
        'subcategories_df': pd.read_sql_query("SELECT id, name, category FROM sub_category", conn),
    }
    conn.close()
    lookup['categories_df']['sector'] = lookup['categories_df']['sector'].astype(str).astype(int)
    lookup['subcategories_df']['category'] = lookup['subcategories_df']['category'].astype(str).astype(int)

    window = tk.Toplevel()
    window.title("Add New")
    window.geometry("600x400")
    window.update_idletasks()
    w = window.winfo_width()
    h = window.winfo_height()
    x = (window.winfo_screenwidth() // 2) - (w // 2)
    y = (window.winfo_screenheight() // 2) - (h // 2)
    window.geometry(f"{w}x{h}+{x}+{y}")

    selected_sector = tk.StringVar()
    selected_category = tk.StringVar()
    selected_subcategory = tk.StringVar()

    # Input Variables
    name1_var = tk.StringVar()
    desc1_var = tk.StringVar()
    is_income_var = tk.BooleanVar()
    name2_var = tk.StringVar()
    desc2_var = tk.StringVar()
    is_essential_var = tk.BooleanVar()
    name3_var = tk.StringVar()
    desc3_var = tk.StringVar()

    # Layout grid
    for i in range(3):
        window.grid_rowconfigure(i, weight=1)
        window.grid_columnconfigure(i, weight=1)

    # --- LEFT: Dropdowns ---
    selected_sector = tk.StringVar()
    selected_category = tk.StringVar()
    selected_subcategory = tk.StringVar()

    sector_names = [""] + lookup['sectors_df']["name"].tolist()
    dropdown_sector = ttk.Combobox(window, values=sector_names, textvariable=selected_sector, state="readonly")
    dropdown_sector.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

    dropdown_category = ttk.Combobox(window, values=[""], textvariable=selected_category, state="readonly")
    dropdown_category.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

    dropdown_subcategory = ttk.Combobox(window, values=[""], textvariable=selected_subcategory, state="readonly")
    dropdown_subcategory.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

    # Update category options when sector changes
    def update_categories(event=None):
        selected = selected_sector.get()
        print("Selected Sector:", selected)
        print(lookup['categories_df'])
        print(lookup['subcategories_df'])
        print(lookup['sectors_df'])
        if not selected:
            dropdown_category['values'] = []
            return

        matches = lookup['sectors_df'].loc[lookup['sectors_df']['name'] == selected, 'id']
        if matches.empty:
            dropdown_category['values'] = []
            return

        sector_id = int(matches.values[0])
        cat_df = lookup['categories_df'][lookup['categories_df']['sector'] == sector_id]
        print("Matching Categories:\n", cat_df)

        cat_options = cat_df['name'].tolist()
        dropdown_category['values'] = cat_options or ['(no matches)']
        selected_category.set('')
        selected_subcategory.set('')
        dropdown_subcategory['values'] = []

    # Update subcategory options when category changes
    def update_subcategories(event=None):
        selected = selected_category.get()
        if not selected:
            dropdown_subcategory['values'] = []
            return

        matches = lookup['categories_df'].loc[lookup['categories_df']['name'] == selected, 'id']
        if matches.empty:
            dropdown_subcategory['values'] = []
            return

        category_id = int(matches.values[0])
        sub_df = lookup['subcategories_df'][lookup['subcategories_df']['category'] == category_id]
        sub_options = sub_df['name'].tolist()
        dropdown_subcategory['values'] = sub_options or ['(no matches)']

    dropdown_sector.bind("<<ComboboxSelected>>", update_categories)
    dropdown_category.bind("<<ComboboxSelected>>", update_subcategories)

    # --- RIGHT: Input Sections ---
    name1_var = tk.StringVar()
    desc1_var = tk.StringVar()
    is_income_var = tk.BooleanVar()

    name2_var = tk.StringVar()
    desc2_var = tk.StringVar()
    is_essential_var = tk.BooleanVar()

    name3_var = tk.StringVar()
    desc3_var = tk.StringVar()

    # Section 1
    frame1 = tk.Frame(window)
    frame1.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
    tk.Label(frame1, text="Name & Description").pack()
    tk.Entry(frame1, textvariable=name1_var).pack(fill="x")
    tk.Entry(frame1, textvariable=desc1_var).pack(fill="x")
    tk.Checkbutton(frame1, text="Is this income?", variable=is_income_var).pack()

    # Section 2
    frame2 = tk.Frame(window)
    frame2.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
    tk.Label(frame2, text="Name & Description").pack()
    tk.Entry(frame2, textvariable=name2_var).pack(fill="x")
    tk.Entry(frame2, textvariable=desc2_var).pack(fill="x")
    cb_essential = tk.Checkbutton(frame2, text="Is this an essential expense?", variable=is_essential_var)
    cb_essential.pack()

    def toggle_essential(*args):
        if is_income_var.get():
            cb_essential.config(state="disabled")
            is_essential_var.set(False)
        else:
            cb_essential.config(state="normal")

    is_income_var.trace_add("write", toggle_essential)

    # Section 3
    frame3 = tk.Frame(window)
    frame3.grid(row=2, column=1, sticky="nsew", padx=10, pady=10)
    tk.Label(frame3, text="Name & Description").pack()
    tk.Entry(frame3, textvariable=name3_var).pack(fill="x")
    tk.Entry(frame3, textvariable=desc3_var).pack(fill="x")

    def save():
        sector_name = name1_var.get().strip()
        sector_desc = desc1_var.get().strip()
        is_income = is_income_var.get()
        category_name = name2_var.get().strip()
        category_desc = desc2_var.get().strip()
        is_essential = is_essential_var.get()
        subcat_name = name3_var.get().strip()
        subcat_desc = desc3_var.get().strip()

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        owner_id = 1

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        sector_id = None
        if sector_name:
            cursor.execute("""
                INSERT INTO sector (name, description, date_created, owner, is_income)
                VALUES (?, ?, ?, ?, ?)
            """, (sector_name, sector_desc, now, owner_id, int(is_income)))
            sector_id = cursor.lastrowid

        category_id = None
        if category_name and (sector_id or selected_sector.get()):
            if not sector_id:
                sector_id = lookup['sectors_df'].loc[lookup['sectors_df']['name'] == selected_sector.get(), 'id'].values[0]
            cursor.execute("""
                INSERT INTO category (name, description, date_created, is_essential, sector, owner)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (category_name, category_desc, now, int(is_essential), sector_id, owner_id))
            category_id = cursor.lastrowid

        if subcat_name and (category_id or selected_category.get()):
            if not category_id:
                category_id = lookup['categories_df'].loc[lookup['categories_df']['name'] == selected_category.get(), 'id'].values[0]
            cursor.execute("""
                INSERT INTO sub_category (name, description, date_created, owner, category)
                VALUES (?, ?, ?, ?, ?)
            """, (subcat_name, subcat_desc, now, owner_id, category_id))

        conn.commit()
        conn.close()
        window.destroy()  # Exit after insertion only

    tk.Button(window, text="Save", command=save).place(relx=0.5, rely=1.0, anchor="s", y=-10)
    window.grab_set()  # Make this window modal
    window.wait_window()  # Wait for the window to close before continuing
## UPDATE VIEW DF WITH NEW CATEGORY INSTANCE ##
def add_new_combo_from_row(desc_summary_df: pd.DataFrame, df: pd.DataFrame, row_idx: int) -> pd.DataFrame:
        processed_desc = df.at[row_idx, 'processed_description']
        subcat_id = df.at[row_idx, 'sub_category']

            # Check if the combination already exists
        exists = (
        (desc_summary_df['processed_description'] == processed_desc) &
        (desc_summary_df['sub_category'] == subcat_id)
    ).any()

        if exists:
            return desc_summary_df  # Do nothing, return original
        new_row = {
            'processed_description': processed_desc,
            'sub_category': subcat_id,
            'occurrence_count': 1
        }
        return pd.concat([desc_summary_df, pd.DataFrame([new_row])], ignore_index=True)

## MANUALY SELECT CATEGORY ##
def manual_assign(df, row_idx, db_path="main.db"):
    # Connect to DB and fetch lookup tables
    conn = sqlite3.connect(db_path)
    lookup = {
        'sectors_df': pd.read_sql_query("SELECT id, name FROM sector", conn),
        'categories_df': pd.read_sql_query("SELECT id, name, sector FROM category", conn),
        'subcategories_df': pd.read_sql_query("SELECT id, name, category FROM sub_category", conn),
    }
    conn.close()
    lookup['categories_df']['sector'] = lookup['categories_df']['sector'].astype(str).astype(int)
    lookup['subcategories_df']['category'] = lookup['subcategories_df']['category'].astype(str).astype(int)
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
    sector_dropdown['values'] = lookup['sectors_df']['name'].tolist()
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
    def update_categories(event=None):
        selected = selected_sector.get()
        print("Selected Sector:", selected)
        print(lookup['categories_df'])
        print(lookup['subcategories_df'])
        print(lookup['sectors_df'])
        if not selected:
            category_dropdown['values'] = []
            return

        matches = lookup['sectors_df'].loc[lookup['sectors_df']['name'] == selected, 'id']
        if matches.empty:
            category_dropdown['values'] = []
            return

        sector_id = int(matches.values[0])
        cat_df = lookup['categories_df'][lookup['categories_df']['sector'] == sector_id]
        print("Matching Categories:\n", cat_df)

        cat_options = cat_df['name'].tolist()
        category_dropdown['values'] = cat_options or ['(no matches)']
        selected_category.set('')
        selected_subcategory.set('')
        subcategory_dropdown['values'] = []

    # Update subcategory options when category changes
    def update_subcategories(event=None):
        selected = selected_category.get()
        if not selected:
            subcategory_dropdown['values'] = []
            return

        matches = lookup['categories_df'].loc[lookup['categories_df']['name'] == selected, 'id']
        if matches.empty:
            subcategory_dropdown['values'] = []
            return

        category_id = int(matches.values[0])
        sub_df = lookup['subcategories_df'][lookup['subcategories_df']['category'] == category_id]
        sub_options = sub_df['name'].tolist()
        subcategory_dropdown['values'] = sub_options or ['(no matches)']

    sector_dropdown.bind("<<ComboboxSelected>>", update_categories)
    category_dropdown.bind("<<ComboboxSelected>>", update_subcategories)

    # Confirm button logic
    def confirm_selection():
        selected_subcat = selected_subcategory.get()
        if selected_subcat:
            subcat_id = lookup['subcategories_df'].loc[
                lookup['subcategories_df']['name'] == selected_subcat, 'id'
            ].values[0]
            df.at[row_idx, 'sub_category'] = subcat_id  # ✅ assign directly to df
            
            window.destroy()

    def create_new():
        add_new(db_path)  # Insert new values to DB only
        conn = sqlite3.connect(db_path)
        lookup['sectors_df'] = pd.read_sql_query("SELECT id, name FROM sector", conn)
        lookup['categories_df'] = pd.read_sql_query("SELECT id, name, sector FROM category", conn)
        lookup['subcategories_df'] = pd.read_sql_query("SELECT id, name, category FROM sub_category", conn)
        conn.close()
        lookup['categories_df']['sector'] = lookup['categories_df']['sector'].astype(str).astype(int)
        lookup['subcategories_df']['category'] = lookup['subcategories_df']['category'].astype(str).astype(int)
        
        # Update sector dropdown and reset selections
        sector_dropdown['values'] = lookup['sectors_df']['name'].tolist()
        selected_sector.set('')
        selected_category.set('')
        selected_subcategory.set('')
        category_dropdown['values'] = []
        subcategory_dropdown['values'] = []
    tk.Button(window, text="Confirm", command=confirm_selection).pack(pady=10)
    tk.Button(window, text="Create New", command=create_new).pack(pady=10)

    window.grab_set()
    window.wait_window()

 
 #This function handles multiple matches. 
def multi_match(df, row_idx, matches_df, db_path="main.db"):
    window = tk.Toplevel()
    window.title("Multiple Matches Found")

    row = df.loc[row_idx]

    # Description of the row in question
    tk.Label(window, text=f"Multiple matches for transaction:\n{row}", justify='left', font=('Arial', 10)).pack(pady=10)

    # Scrollable frame
    list_frame = tk.Frame(window)
    list_frame.pack(fill='both', expand=True)

    canvas = tk.Canvas(list_frame)
    scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Sort by occurrence count
    matches_df = matches_df.sort_values(by="occurrence_count", ascending=False).reset_index(drop=True)

    selected_index = tk.IntVar(value=-1)  # No default selection
    

    def on_select():
        select_button.config(state="normal")

    # Display radio buttons for single selection
    for i, match in matches_df.iterrows():
        radio = tk.Radiobutton(
            scrollable_frame,
            text=f"Subcategory ID: {match['sub_category']} | Occurrences: {match['occurrence_count']}",
            variable=selected_index,
            value=i,
            command=on_select,
            anchor="w",
            justify="left",
            wraplength=600
        )
        radio.pack(fill="x", padx=10, pady=4)

    # Select callback
    def confirm_selection():
        idx = selected_index.get()
        if idx == -1:
            messagebox.showwarning("No Selection", "Please select one of the options.")
            return
        chosen = matches_df.iloc[idx]
        matches_df.at[idx, 'occurrence_count'] += 1  # Increment occurrence count
        df.at[row_idx, 'sub_category'] = chosen['sub_category']
        window.destroy()

    # Add new category callback
    def create_new_category():
        window.destroy()
        manual_assign(df, row_idx, db_path)

    # Action buttons
    button_frame = tk.Frame(window)
    button_frame.pack(pady=10)
    select_button = tk.Button(button_frame, text="Select", state="disabled")
    select_button.config(command=confirm_selection)
    select_button.pack(side="left", padx=10)

    tk.Button(button_frame, text="Add New", command=create_new_category).pack(side="left", padx=10)

    window.grab_set()
    window.wait_window()
    return 
    
#The first function will compare the processed description to the sub_category table and return the sub_category id.
def compare_and_assign_subcategory(df: pd.DataFrame, col_name: str, db_path: str) -> pd.DataFrame:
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
    query = "SELECT processed_description, sub_category FROM description_summary"
    desc_summary_df = pd.read_sql_query(query, conn)
    print(desc_summary_df)
    conn.close()

    # 🔧 Fix sub_category type
    desc_summary_df['sub_category'] = desc_summary_df['sub_category'].apply(
        lambda x: int(x.decode()) if isinstance(x, bytes) else int(x))

    # ✅ Now it's safe to group
    desc_summary_df['occurrence_count'] = desc_summary_df.groupby(
        ['processed_description', 'sub_category']
    )['sub_category'].transform('count')
    conn.close()
    
        
    
    for idx, row in df.iterrows():
        val = row[col_name]
        
        # Find all matches in the view
        matches = desc_summary_df[desc_summary_df['processed_description'] == val]
        
        if len(matches) == 1:
            # Single match: assign sub_category_id
            df.at[idx, 'sub_category'] = matches.iloc[0]['sub_category']
        
        elif len(matches) == 0:
            manual_assign(df, idx, db_path)
            desc_summary_df = add_new_combo_from_row(desc_summary_df, df, idx)
            print("new", desc_summary_df)
        else:
            # Multiple matches: call function_B
            multi_match(df, idx, matches, db_path="main.db")            
            desc_summary_df = add_new_combo_from_row(desc_summary_df, df, idx)
            desc_summary_df.at[idx, 'occurrence_count'] += 1  # Increment occurrence count
            print("new", desc_summary_df)
    show_processed(df)
    upload_new(df, db_path="main.db")
    return df

#Finalisation & Report.
#This function adds the new data to the db and refreshes the main view
def upload_new(df: pd.DataFrame, db_path: str = "main.db"):
    """
    Uploads the processed DataFrame to the database and refreshes the main view.
    
    Args:
        df (pd.DataFrame): Processed DataFrame to upload
        db_path (str): Path to the SQLite database
    """
    df['date'] = df['date'].astype(str)
    df['date_processed'] = df['date_processed'].astype(str)
    df['processed_description'] = df['processed_description'].astype(str)
    df['account'] = df['account'].astype(int)
    df['sub_category'] = df['sub_category'].astype(int)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    print(df)

    # Insert each row into the transactions table
    for _, row in df.iterrows():
        cursor.execute('''
            INSERT INTO main (date, amount, description, balance, account, processed_description, date_processed, sub_category, last_edited)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            row['date'], row['amount'], row['description'], row['balance'],
            row['account'], row['processed_description'], row['date_processed'], row['sub_category'], row['date_processed']
        ))

    conn.commit()
    conn.close()
    
    # Refresh main view or any other necessary UI components
    print("Data uploaded successfully.")