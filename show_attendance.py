import pandas as pd
from glob import glob
import os
import tkinter
import csv
import tkinter as tk
from tkinter import *

def subjectchoose(text_to_speech):
    def calculate_attendance():
        student_id = tx.get().strip()
        if not student_id:
            t = 'Please enter the student ID.'
            text_to_speech(t)
            return

        # Check if the attendance file for the student ID exists
        attendance_file = f"Attendance/{student_id}_*.csv"
        filenames = glob(attendance_file)
        if not filenames:
            t = f"No attendance files found for student ID '{student_id}'."
            text_to_speech(t)
            print(t)
            return

        # Read and display the CSV file
        try:
            for file in filenames:
                df = pd.read_csv(file)
                print(f"Displaying attendance for {student_id} from file: {file}")
                root = tkinter.Tk()
                root.title(f"Attendance of {student_id}")
                root.configure(background="black")
                with open(file) as f:
                    reader = csv.reader(f)
                    r = 0
                    for col in reader:
                        c = 0
                        for row in col:
                            label = tkinter.Label(
                                root,
                                width=10,
                                height=1,
                                fg="yellow",
                                font=("times", 15, " bold "),
                                bg="black",
                                text=row,
                                relief=tkinter.RIDGE,
                            )
                            label.grid(row=r, column=c)
                            c += 1
                        r += 1
                root.mainloop()
        except Exception as e:
            t = f"Error displaying attendance: {e}"
            text_to_speech(t)
            print(t)
            return

    subject = Tk()
    subject.title("Student ID...")
    subject.geometry("580x320")
    subject.resizable(0, 0)
    subject.configure(background="black")
    titl = tk.Label(subject, bg="black", relief=RIDGE, bd=10, font=("arial", 30))
    titl.pack(fill=X)
    titl = tk.Label(
        subject,
        text="Enter Student ID for Attendance",
        bg="black",
        fg="green",
        font=("arial", 25),
    )
    titl.place(x=50, y=12)

    def Attf():
        student_id = tx.get().strip()
        if not student_id:
            t = "Please enter the student ID!!!"
            text_to_speech(t)
            return

        attendance_file = f"Attendance/{student_id}_*.csv"
        filenames = glob(attendance_file)
        if filenames:
            try:
                for file in filenames:
                    os.startfile(file)  # Open with default application (Excel)
            except Exception as e:
                err_msg = f"Error opening file for student ID {student_id}: {e}"
                print(err_msg)
                text_to_speech("Could not open the attendance file.")
                tkinter.messagebox.showerror("Error", err_msg)
        else:
            err_msg = f"Attendance file not found for student ID: {student_id}"
            print(err_msg)
            text_to_speech(err_msg)
            tkinter.messagebox.showwarning("Not Found", err_msg)

    attf = tk.Button(
        subject,
        text="Check Sheets",
        command=Attf,
        bd=7,
        font=("times new roman", 15),
        bg="black",
        fg="yellow",
        height=2,
        width=10,
        relief=RIDGE,
    )
    attf.place(x=360, y=170)

    sub = tk.Label(
        subject,
        text="Enter Student ID",
        width=15,
        height=2,
        bg="black",
        fg="yellow",
        bd=5,
        relief=RIDGE,
        font=("times new roman", 15),
    )
    sub.place(x=50, y=100)

    tx = tk.Entry(
        subject,
        width=15,
        bd=5,
        bg="black",
        fg="yellow",
        relief=RIDGE,
        font=("times", 30, "bold"),
    )
    tx.place(x=190, y=100)

    fill_a = tk.Button(
        subject,
        text="View Attendance",
        command=calculate_attendance,
        bd=7,
        font=("times new roman", 15),
        bg="black",
        fg="yellow",
        height=2,
        width=12,
        relief=RIDGE,
    )
    fill_a.place(x=195, y=170)
    subject.mainloop()
