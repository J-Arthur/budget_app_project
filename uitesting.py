from tkinter import *
#The root variable is being created using the Tk() class from the tkinter module. This creates a new window.
# The Tk() class is the main window of the application and is used to create the GUI.
root = Tk()
#This creates a label widget and allocates it to the root window then outlines the static text it will display.
# The Label widget is used to display text or images in a window.
myLabel1 = Label(root, text="I did it Dad, are you proud of me?")
myLabel2 = Label(root, text="I have learned the ancient magics")
insult = Entry(root, width=50, borderwidth=5)
insult.insert(0, "What is your name?")
def button1Click():
    myLabel3 = Label(root, text="You smell, " + insult.get())
    myLabel3.grid(row=2, column=2)
#Button widgets are clickable and trigger an event(a function).
myButton = Button(root, text="Find out your future", command=button1Click)


#the pack() method is one of the ways to actually put a widget into a window/have it actually show up on screen.
#myLabel.pack()



#the grid() method will also push something to the window and place it at the specified location. X and Y. Pretty self explanatory.
myLabel1.grid(row=0, column=0)
myLabel2.grid(row=0, column=3)
myButton.grid(row=2, column=1)
insult.grid(row=1, column=1)


#ALL GUI applications are themselves endless loops. Constantly checking for change and updating accordingly. 
#this specific line is calling the main loop of the root, which we defined as Tk() thus opening a window. 
#all child widgets of root will fall into this loop. Any that arent will be ignored.
root.mainloop()