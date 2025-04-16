from tkinter import *
#create the main window and give it a title
root = Tk()
root.title("The Worst Calculator")

#Create the "screen" of the calculator. Set the position, how many columns it will span and add padding.
e = Entry(root, width=35, borderwidth=5)
e.grid(row=0, column=0, columnspan=3, padx=10, pady=10)

def button_add(number):
    #get the current value in the entry field
    current = e.get()
    #clear the entry field
    e.delete(0, END)
    e.insert(0, str(current) + str(number)) #add the new value to the entry field
    #add the new value to the entry field

    return

#outline number buttons
button1 = Button(root, text="1", padx=40, pady=20, command=lambda: button_add(1))
button2 = Button(root, text="2", padx=40, pady=20, command=lambda: button_add(2))
button3 = Button(root, text="3", padx=40, pady=20, command=lambda: button_add(3))
button4 = Button(root, text="4", padx=40, pady=20, command=lambda: button_add(4))
button5 = Button(root, text="5", padx=40, pady=20, command=lambda: button_add(5))
button6 = Button(root, text="6", padx=40, pady=20, command=lambda: button_add(6))
button7 = Button(root, text="7", padx=40, pady=20, command=lambda: button_add(7))
button8 = Button(root, text="8", padx=40, pady=20, command=lambda: button_add(8))
button9 = Button(root, text="9", padx=40, pady=20, command=lambda: button_add(9))
button0 = Button(root, text="0", padx=40, pady=20, command=lambda: button_add(0))
#outline operator buttons
button_addition = Button(root, text="+", padx=39, pady=20, command=button_add)
button_equal = Button(root, text="=", padx=91, pady=20, command=button_add)
button_clear = Button(root, text="Clear", padx=79, pady=20, command=button_add)

#add buttons to screen
button1.grid(row=3, column=0)
button2.grid(row=3, column=1)
button3.grid(row=3, column=2)

button4.grid(row=2, column=0)
button5.grid(row=2, column=1)
button6.grid(row=2, column=2)

button7.grid(row=1, column=0)
button8.grid(row=1, column=1)
button9.grid(row=1, column=2)

button0.grid(row=4, column=0)

#add operators to screen
button_addition.grid(row=5, column=0)
button_equal.grid(row=5, column=1, columnspan=2)
button_clear.grid(row=4, column=1, columnspan=2)
#run the main loop to keep the window open

root.mainloop()