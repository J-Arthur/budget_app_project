#this file will contain all the categorisation and data processing functions

import pandas as pd
import sqlite3
import csv
from datetime import datetime
from collections import defaultdict
import re
from tkinter import Toplevel, StringVar, Entry, Button, messagebox, ttk, filedialog

#select file to process & display in text box
def open_file():
    filepath = filedialog.askopenfilename(
        title="Choose a file",
        filetypes=(("CSV files", "*.csv"), ("All files", "*.*"))
    )
    if not filepath:
        return
    with open(filepath, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        data = list(reader)  # Read all rows into a list
        
    if not data:  # If the CSV is empty, show an error message
        messagebox.showerror("Error", "The selected file is empty.")
        return
    
    display_column_mapping_ui(data)  # Call the function to display the mapping UI
    
#this will determine what order the columns of the csv are in, assign the correct names.
def display_column_mapping_ui(root,data):
    window = Toplevel(root)  # Create a new window
    window.title("Map CSV Columns")
    window.geometry("1000x600")  # Set window size

    options = ["Date", "Amount", "Description", "Balance"]  # Predefined column role options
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
        for row in data:
            date = row[column_mapping.get("Date")]
            amount = row[column_mapping.get("Amount")]
            description = row[column_mapping.get("Description")]
            balance = row[column_mapping.get("Balance")]
            print(date, amount, description, balance)
            
    # Add a continue button to finalize mapping
    continue_btn = Button(window, text="Continue", command=validate_and_continue)
    continue_btn.grid(row=21, column=0, columnspan=len(data[0]), pady=10)  # Span across all columns
 
def format_csv():
    return

    
    
    
    
    

#process the description strings and ensure columns are in the correct format
def preprocess_file(filepath):
    new_data = pd.read_csv(filepath)
    
    
    