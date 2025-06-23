from tkinter import *
from tkinter import filedialog, ttk, messagebox
import csv
from newprocessing2 import open_file
from data_layout import on_startup

#this finds the current monitors resolution and centers the window
def center_window(win, width=800, height=600):
    win.update_idletasks()  # Makes sure winfo_screenwidth() is accurate
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()

    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    
    win.geometry(f"{width}x{height}+{x}+{y}")

# create inital window. Frame for aranging widgets. Add a scroll bar and assign it to the text box
root = Tk()
root.title("Lets hope this works")
#calls the centering function. 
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

getCSV = Button(frameP, text="Begin Processing", command=lambda:open_file(root))
getCSV.grid(row=0, column=2, padx=10, pady=10)

currentFile = Text(frameP, wrap= 'word', width= 40, height= 20, yscrollcommand=scroll.set)
currentFile.grid(row=1, column=2, columnspan= 3, padx=10, pady=10)
currentFile.insert(END, "No file selected yet.")


root.after(0, on_startup) #calls to check the db exists when program starts.
root.mainloop()