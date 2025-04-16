from tkinter import *
from tkinter import filedialog, ttk, messagebox
import csv
from processing import display_column_mapping_ui
# Import the function from main.py
#this finds the current monitors resolution and centers the window


def center_window(win, width=800, height=600):
    win.update_idletasks()  # Makes sure winfo_screenwidth() is accurate
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()

    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    
    win.geometry(f"{width}x{height}+{x}+{y}")
    
 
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
    
    display_column_mapping_ui(root, data) 


# create window. Frame for aranging widgets. Add a scroll bar and assign it to the text box
root = Tk()
root.title("Lets hope this works")
center_window(root, 800, 600)

#The "metrics" display labels for the main screen. 
#they cover the top half of the main screen and have their own fram for any later changes ect.
frameDisplay = Frame(root)
frameDisplay.grid(row=0, column = 0, padx=15, pady=15, sticky='nsew')

ytdLabel = Label(frameDisplay, text="YTD")
mtdLabel = Label(frameDisplay, text="MTD")
lastWeekLabel = Label(frameDisplay, text="Last Week")
ytddeltaLabel = Label(frameDisplay, text="%")
mtddeltaLabel = Label(frameDisplay, text="%")
lastWeekdeltaLabel = Label(frameDisplay, text="%")
lastytdLabel = Label(frameDisplay, text="last year")
lastmtdLabel = Label(frameDisplay, text="last month")
previousWeekLabel = Label(frameDisplay, text="previous Week")


ytdLabel.grid(row = 0, column = 0 , padx=10, pady=10)
mtdLabel.grid(row = 0, column = 1 , padx=10, pady=10)
lastWeekLabel.grid(row = 0, column = 2 , padx=10, pady=10)
ytddeltaLabel.grid(row = 1, column = 0 , padx=10, pady=10)
mtddeltaLabel.grid(row = 1, column = 1 , padx=10, pady=10)
lastWeekdeltaLabel.grid(row = 1, column = 2 , padx=10, pady=10)
lastytdLabel.grid(row = 2, column = 0 , padx=10, pady=10)
lastmtdLabel.grid(row = 2, column = 1 , padx=10, pady=10)
previousWeekLabel.grid(row = 2, column = 2 , padx=10, pady=10)

#this is the bottom half of the main screen. It will eventually be a scrollable list of all transactions.
#it will also have all the functional buttons. 
frameP = Frame(root)
frameP.grid(row=1, column=0, padx=15, pady=15, sticky='nsew')
frameP.columnconfigure(0, weight=1)

scroll = Scrollbar(frameP)
scroll.grid(row=0, column=3, sticky='ns')

getCSV = Button(frameP, text="Begin Processing", command=open_file)
getCSV.grid(row=0, column=2, padx=10, pady=10)

currentFile = Text(frameP, wrap= 'word', width= 40, height= 20, yscrollcommand=scroll.set)
currentFile.grid(row=1, column=2, columnspan= 3, padx=10, pady=10)
currentFile.insert(END, "No file selected yet.")












root.mainloop()