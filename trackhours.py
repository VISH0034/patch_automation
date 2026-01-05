#Create a new Python file and import the required libraries:

import pandas as pd
import tkinter as tk
from tkinter import messagebox
import os
from openpyxl import Workbook, load_workbook


#Define a function to save the utilization hours to the spreadsheet:


def save_hours():
    # Get the entered values
    user = user_entry.get()
    date = date_entry.get()
    hours = hours_entry.get()

    # Create a new workbook if it doesn't exist or open it if it does
    file_path = "utilization_hours.xlsx"
    if not os.path.exists(file_path):
        workbook = load_workbook(filename=file_path,writable_only=True)
        worksheet = workbook.create_sheet("Utilization Hours")
    else:
        workbook = load_workbook(filename=file_path)
        worksheet = workbook["Utilization Hours"]

    # Add the new row to the worksheet
    row_index = worksheet.max_row + 1
    worksheet.cell(row=row_index, column=1).value = user
    worksheet.cell(row=row_index, column=2).value = date
    worksheet.cell(row=row_index, column=3).value = hours

    # Save the workbook
    workbook.save(filename=file_path)

    # Display a success message
    messagebox.showinfo("Success", "Utilization hours saved successfully!")


#Create the frontend GUI using `tkinter`:

# Create the main window
root = tk.Tk()
root.title("Utilization Hours Tracker")

# Create labels and entry fields for user, date, and hours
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
save_button.grid(row=3, columnspan=2, padx=10, pady=10)

# Run the main loop
root.mainloop()