#Create a new Python file and import the required libraries:

import pandas as pd
import tkinter as tk
import os.path
from tkinter import messagebox


#Define a function to save the utilization hours to the spreadsheet:


def save_hours():
    # Get the entered values
    user = user_entry.get()
    date = date_entry.get()
    hours = hours_entry.get()
    customer = customer_entry.get()

    # Create a new DataFrame or append to an existing one
    file_path = "utilization_hours_customerwise.xlsx"
    if not os.path.exists(file_path):
        df = pd.DataFrame(columns=["Customer", "User", "Date", "Hours"])
    else:
        df = pd.read_excel(file_path)

    # Add a new row to the DataFrame
    df.loc[len(df)] = {"Customer": customer, "User": user, "Date": date, "Hours": hours}

    # Save the DataFrame to an Excel file
    df.to_excel(file_path, index=False)

    # Display a success message
    messagebox.showinfo("Success", "Utilization hours saved successfully!")


#Create the frontend GUI using `tkinter`:


# Create the main window
root = tk.Tk()
root.title("Utilization Hours Tracker")

# Create labels and entry fields for user, date, and hours

customer_label = tk.Label(root, text="Customer:")
customer_label.grid(row=3, column=0, padx=10, pady=10)
customer_entry = tk.Entry(root)
customer_entry.grid(row=3, column=1, padx=10, pady=10)

user_label = tk.Label(root, text="User:")
user_label.grid(row=0, column=0, padx=10, pady=10)
user_entry = tk.Entry(root)
user_entry.grid(row=0, column=1, padx=10, pady=10)

date_label = tk.Label(root, text="Date:")
date_label.grid(row=1, column=0, padx=10, pady=10)
date_entry = tk.Entry(root)
date_entry.grid(row=1, column=1, padx=10, pady=10)

hours_label = tk.Label(root, text="Hours:")
hours_label.grid(row=2, column=0, padx=10, pady=10)
hours_entry = tk.Entry(root)
hours_entry.grid(row=2, column=1, padx=10, pady=10)

# Create a button to save the hours
save_button = tk.Button(root, text="Save Hours", command=save_hours)
save_button.grid(row=4, columnspan=2, padx=10, pady=10)

# Run the main loop
root.mainloop()