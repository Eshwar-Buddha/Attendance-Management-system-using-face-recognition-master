import tkinter as tk
from tkinter import *
import os, cv2
import shutil
import csv
import numpy as np
from PIL import ImageTk, Image
import pandas as pd
import datetime
import time
import tkinter.font as font
import pyttsx3
import tkinter.messagebox
import tkinter.ttk as ttk

# Initialize face detector
haarcasecade_path = "haarcascade_frontalface_default.xml"
detector = cv2.CascadeClassifier(haarcasecade_path)

# project module
import show_attendance
import takeImage
import trainImage
import automaticAttedance

# Global variables for UI elements (if needed later)
# name_entry, id_entry, email_entry, subject_entry, status_label, message_label etc.
status_label = None # Declare status_label globally

# Colors
bg_color = "#34495e"  # Dark blue-grey from image
button_blue = "#5dade2" # Light blue from image
button_red = "#e74c3c"  # Red from image
button_grey = "#bdc3c7" # Grey from image
text_color = "white"

# Paths
icon_path = "UI_Image/verifyy.png"
trainimagelabel_path = "./TrainingImageLabel/Trainner.yml"
trainimage_path = "TrainingImage"
studentdetail_path = "./StudentDetails/studentdetails.csv"
attendance_path = "Attendance"

# --------------Functions------------------

# Function to speak text
engine = pyttsx3.init()
def text_to_speech(text):
    engine.say(text)
    engine.runAndWait()

# Function to get text and check
def check_haarcascadefile():
    exists = os.path.isfile(haarcasecade_path)
    if exists:
        pass
    else:
        tkinter.messagebox.showerror(
            "Major Error",
            "Haarcascade file not found. Please download it form GitHub.",
        )
        root.destroy()

# Function to check student details csv
def check_csv():
    if not os.path.exists("./StudentDetails/"):
        os.makedirs("./StudentDetails/")
    if not os.path.isfile(studentdetail_path):
         with open(studentdetail_path, "a+") as f:
            writer = csv.writer(f)
            writer.writerow(["Id", "Name", "Email"])

# Function to destroy Attendance window
def destroytakeAttendanceUI():
    window.destroy()

# Function to destroy Registration window
def destroyTakeImageUI():
    window.destroy()

# --- Safe UI Update Function ---
# Helper function to safely update status labels, checking if the widget exists
def safe_update_label(label_widget, text, fg_color):
    try:
        if label_widget and label_widget.winfo_exists():
            label_widget.config(text=text, fg=fg_color)
        else:
            print(f"Status label widget does not exist. Message: {text}")
    except tk.TclError as e:
        print(f"Error updating status label: {e}. Message: {text}")
    except Exception as e:
        print(f"Unexpected error updating status label: {e}. Message: {text}")

# ---------Delete Stored Data Function---------
def delete_stored_data():
    main_status_label = None # Initialize
    try:
        # Access the main window's status label
        main_status_label = root.children.get('!label2') # Assumes main status label is named '!label2'
        if not main_status_label:
             # Fallback if name lookup fails
             try:
                 # Find the last Label widget packed into the root window
                 main_status_label = [widget for widget in root.pack_slaves() if isinstance(widget, tk.Label)][-1]
             except (IndexError, KeyError, tk.TclError):
                 print("Error: Could not find the main status label to update.")
                 text_to_speech("Error: Status label not found.")
                 tkinter.messagebox.showerror("Error", "Could not find the main status label to update.")
                 return # Cannot proceed without status label

        confirm = tkinter.messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete all stored student images, details, trained models, and attendance records? This action cannot be undone.")
        if not confirm:
            safe_update_label(main_status_label, "Deletion cancelled.", text_color)
            text_to_speech("Deletion cancelled.")
            return

        all_deleted = True
        messages = []

        # Define paths locally or ensure they are accessible
        local_trainimage_path = "TrainingImage"
        local_trainimagelabel_path = "./TrainingImageLabel/Trainner.yml"
        local_studentdetail_path = "./StudentDetails/studentdetails.csv"
        local_attendance_path = "Attendance"

        # --- Delete Training Images ---
        if os.path.exists(local_trainimage_path):
            try:
                shutil.rmtree(local_trainimage_path)
                messages.append("Training images deleted.")
            except Exception as e:
                messages.append(f"Error deleting training images: {e}")
                all_deleted = False
                print(f"Error deleting training images: {e}")
        else:
            messages.append("Training images directory not found.")

        # Recreate TrainingImage directory
        os.makedirs(local_trainimage_path, exist_ok=True)

        # --- Delete Trained Model File ---
        if os.path.exists(local_trainimagelabel_path):
            try:
                os.remove(local_trainimagelabel_path)
                messages.append("Trained model file deleted.")
            except Exception as e:
                 messages.append(f"Error deleting trained model file: {e}")
                 all_deleted = False
                 print(f"Error deleting trained model file: {e}")
        else:
            messages.append("Trained model file not found.")

        # --- Clear or Remove Student Details CSV ---
        if os.path.exists(local_studentdetail_path):
             try:
                os.remove(local_studentdetail_path)
                # Recreate the header
                with open(local_studentdetail_path, "w", newline='') as f:
                     writer = csv.writer(f)
                     writer.writerow(["Id", "Name", "Email"])
                messages.append("Student details file cleared and recreated.")
             except Exception as e:
                messages.append(f"Error clearing student details: {e}")
                all_deleted = False
                print(f"Error clearing student details: {e}")
        else:
            messages.append("Student details file not found. Creating new one.")
            # Create the file with header if it didn't exist
            with open(local_studentdetail_path, "w", newline='') as f:
                 writer = csv.writer(f)
                 writer.writerow(["Id", "Name", "Email"])

        # --- Clear Attendance Directory ---
        if os.path.exists(local_attendance_path):
            try:
                shutil.rmtree(local_attendance_path)
                messages.append("Attendance records directory cleared.")
            except Exception as e:
                 messages.append(f"Error clearing attendance records: {e}")
                 all_deleted = False
                 print(f"Error clearing attendance records: {e}")
        else:
            messages.append("Attendance directory not found.")
        # Recreate Attendance directory
        os.makedirs(local_attendance_path, exist_ok=True)

        final_message = " | ".join(messages)
        if all_deleted:
            success_msg = "All stored data cleared successfully."
            safe_update_label(main_status_label, success_msg, "green")
            text_to_speech(success_msg)
            print(success_msg)
        else:
             error_msg = "Deletion completed with errors. Check console."
             safe_update_label(main_status_label, error_msg, "orange")
             text_to_speech("Deletion completed with errors.")
             print(f"Deletion completed with errors. Summary: {final_message}")

    except Exception as e:
        error_msg = f"Error during deletion: {e}"
        print(error_msg)
        text_to_speech("An error occurred during deletion.")
        if main_status_label: # Try to update status label even if error occurred mid-process
             safe_update_label(main_status_label, "Deletion failed. Check console.", "red")
        else:
            tkinter.messagebox.showerror("Deletion Error", error_msg)


# --------------Take Image UI------------------
def TakeImageUI():
    check_haarcascadefile()
    check_csv()
    global window, name_entry, id_entry, email_entry, status_label, message_label

    window = tk.Toplevel(root)
    window.title("Register New Student")
    window.geometry("800x600")
    window.configure(bg=bg_color)
    window.resizable(False, False) # Match the original UI (usually not resizable)

    # Main frame
    main_frame = tk.Frame(window, bg=bg_color)
    main_frame.pack(expand=True, fill='both', padx=40, pady=40)

    # Title
    title_label = tk.Label(main_frame,
                          text="Register New Student",
                          font=('Helvetica', 24, 'bold'),
                          bg=bg_color,
                          fg=text_color)
    title_label.pack(pady=(0, 30))

    # Form frame
    form_frame = tk.Frame(main_frame, bg=bg_color)
    form_frame.pack(expand=True)

    # --- Name ---
    name_label = tk.Label(form_frame, text="Enter Name:", font=('Helvetica', 14), bg=bg_color, fg=text_color)
    name_label.grid(row=0, column=0, sticky='w', pady=10, padx=10)
    name_entry = tk.Entry(form_frame, font=('Helvetica', 14), width=30, bg="#ffffff", fg="#333333") # White background for entry
    name_entry.grid(row=0, column=1, pady=10, padx=10)

    # --- ID ---
    id_label = tk.Label(form_frame, text="Enter ID:", font=('Helvetica', 14), bg=bg_color, fg=text_color)
    id_label.grid(row=1, column=0, sticky='w', pady=10, padx=10)
    id_entry = tk.Entry(form_frame, font=('Helvetica', 14), width=30, bg="#ffffff", fg="#333333")
    id_entry.grid(row=1, column=1, pady=10, padx=10)

    # --- Email ---
    email_label = tk.Label(form_frame, text="Enter Email:", font=('Helvetica', 14), bg=bg_color, fg=text_color)
    email_label.grid(row=2, column=0, sticky='w', pady=10, padx=10)
    email_entry = tk.Entry(form_frame, font=('Helvetica', 14), width=30, bg="#ffffff", fg="#333333")
    email_entry.grid(row=2, column=1, pady=10, padx=10)

    # --- Buttons Frame ---
    button_frame = tk.Frame(main_frame, bg=bg_color)
    button_frame.pack(pady=30)

    # --- Take Images Button ---
    take_img_btn = tk.Button(button_frame,
                            text="Take Images",
                            command=lambda: takeImage.TakeImage(
                                haarcasecade_path,
                                trainimage_path,
                                id_entry.get(),
                                name_entry.get(),
                                email_entry.get(),
                                studentdetail_path,
                                message_label,
                                text_to_speech,
                                detector # Pass detector
                            ),
                            font=('Helvetica', 12, 'bold'),
                            bg=button_blue, fg=text_color, width=15, height=2,
                            relief='flat', borderwidth=0)
    take_img_btn.pack(side='left', padx=10)

    # --- Train Images Button ---
    train_img_btn = tk.Button(button_frame,
                             text="Train Images",
                             command=lambda: trainImage.TrainImage(
                                 haarcasecade_path,
                                 trainimage_path,
                                 trainimagelabel_path,
                                 message_label,
                                 text_to_speech,
                                 detector # Pass detector
                             ),
                             font=('Helvetica', 12, 'bold'),
                             bg=button_blue, fg=text_color, width=15, height=2,
                             relief='flat', borderwidth=0)
    train_img_btn.pack(side='left', padx=10)

    # --- Status Label ---
    status_label = tk.Label(main_frame, text="", font=('Helvetica', 12), bg=bg_color, fg=text_color)
    status_label.pack(pady=5)

    # --- Message Label ---
    message_label = tk.Label(main_frame, text="", font=('Helvetica', 12), bg=bg_color, fg=text_color)
    message_label.pack(pady=5)

    # --- Back Button ---
    back_btn = tk.Button(main_frame,
                           text="Back",
                           command=destroyTakeImageUI,
                           font=('Helvetica', 12, 'bold'),
                           bg=button_grey, fg=text_color, width=10, height=2,
                           relief='flat', borderwidth=0)
    back_btn.pack(pady=20)


# -------------Take Attendance UI---------------
def TakeAttendanceUI():
    check_haarcascadefile()
    check_csv()
    global window, subject_entry, status_label, message_label

    window = tk.Toplevel(root)
    window.title("Take Attendance")
    window.geometry("800x600")
    window.configure(bg=bg_color)
    window.resizable(False, False)

    main_frame = tk.Frame(window, bg=bg_color)
    main_frame.pack(expand=True, fill='both', padx=40, pady=40)

    title_label = tk.Label(main_frame,
                           text="Take Attendance",
                           font=('Helvetica', 24, 'bold'),
                           bg=bg_color,
                           fg=text_color)
    title_label.pack(pady=(0, 30))

    form_frame = tk.Frame(main_frame, bg=bg_color)
    form_frame.pack(expand=True)

    # --- Subject ---
    subject_label = tk.Label(form_frame, text="Enter Subject:", font=('Helvetica', 14), bg=bg_color, fg=text_color)
    subject_label.grid(row=0, column=0, sticky='w', pady=10, padx=10)
    subject_entry = tk.Entry(form_frame, font=('Helvetica', 14), width=30, bg="#ffffff", fg="#333333")
    subject_entry.grid(row=0, column=1, pady=10, padx=10)

    # --- Buttons Frame ---
    button_frame = tk.Frame(main_frame, bg=bg_color)
    button_frame.pack(pady=30)

    # --- Take Attendance Button ---
    take_attendance_btn = tk.Button(button_frame,
                                   text="Take Attendance",
                                   command=lambda: automaticAttedance.subject_attendance(
                                       subject_entry.get(),
                                       haarcasecade_path,
                                       trainimagelabel_path,
                                       studentdetail_path,
                                       attendance_path,
                                       message_label,
                                       text_to_speech,
                                       detector
                                   ),
                                   font=('Helvetica', 12, 'bold'),
                                   bg=button_blue, fg=text_color, width=20, height=2,
                                   relief='flat', borderwidth=0)
    take_attendance_btn.pack(side='left', padx=5)

    # --- Status & Message Labels ---
    status_label = tk.Label(main_frame, text="", font=('Helvetica', 12), bg=bg_color, fg=text_color)
    status_label.pack(pady=5)
    message_label = tk.Label(main_frame, text="", font=('Helvetica', 12), bg=bg_color, fg=text_color)
    message_label.pack(pady=5)

     # --- Back Button ---
    back_btn = tk.Button(main_frame,
                           text="Back",
                           command=destroytakeAttendanceUI,
                           font=('Helvetica', 12, 'bold'),
                           bg=button_grey, fg=text_color, width=10, height=2,
                           relief='flat', borderwidth=0)
    back_btn.pack(pady=20)


# ------------- View Attendance Function ---------------
def view_attendance():
    # Call the correct function from show_attendance module
    # Pass the text_to_speech function as it's required by subjectchoose
    show_attendance.subjectchoose(text_to_speech)

# ------------- Automatic Attendance Function ---------------
def automatic_attedance():
    TakeAttendanceUI() # Open the UI to get the subject

# ------------- Wrapped Function Calls for Buttons -------------
def safe_TakeImageUI():
    try:
        TakeImageUI()
    except Exception as e:
        error_msg = f"Error opening registration window: {e}"
        print(error_msg)
        text_to_speech("Error opening registration window.")
        safe_update_label(status_label, error_msg, "red")
        tkinter.messagebox.showerror("Error", error_msg)

def safe_automatic_attedance():
    try:
        automatic_attedance() # This calls TakeAttendanceUI internally
    except Exception as e:
        error_msg = f"Error opening attendance window: {e}"
        print(error_msg)
        text_to_speech("Error opening attendance window.")
        safe_update_label(status_label, error_msg, "red")
        tkinter.messagebox.showerror("Error", error_msg)

def safe_view_attendance():
    try:
        # Call the corrected view_attendance function
        view_attendance() # This now correctly calls subjectchoose
    except Exception as e:
        error_msg = f"Error opening view attendance: {e}"
        print(error_msg)
        text_to_speech("Error viewing attendance.")
        safe_update_label(status_label, error_msg, "red")
        tkinter.messagebox.showerror("Error", error_msg)

def safe_delete_stored_data():
    try:
        delete_stored_data()
    except Exception as e:
        # This top-level catch is a fallback, delete_stored_data has its own internal handling
        error_msg = f"Unexpected error in delete function: {e}"
        print(error_msg)
        text_to_speech("Unexpected error deleting data.")
        safe_update_label(status_label, "Deletion failed unexpectedly. Check console.", "red")
        tkinter.messagebox.showerror("Error", error_msg)

# Add this function to display all members
def view_all_members():
    try:
        with open('StudentDetails/studentdetails.csv', newline='') as csvfile:
            reader = csv.reader(csvfile)
            members = list(reader)
            if members:
                root = tk.Tk()
                root.title("Class Members")
                root.configure(background="black")
                for r, member in enumerate(members):
                    for c, detail in enumerate(member):
                        label = tk.Label(root, text=detail, width=15, height=2, fg="yellow", bg="black", font=("times", 12, "bold"))
                        label.grid(row=r, column=c)
                root.mainloop()
            else:
                print("No members found.")
    except Exception as e:
        print(f"Error reading student details: {e}")

# ------------- Main Function Definition (Moved Here) ------------- #
def main():
    global root # Keep root global, status_label is now top-level global

    # --- Initial Setup Checks ---
    required_dirs = [trainimage_path, attendance_path, "./TrainingImageLabel/", "./StudentDetails/"]
    missing_items = []

    # Check Haar Cascade
    if not os.path.isfile(haarcasecade_path):
        missing_items.append(f"Haar Cascade file ({haarcasecade_path})")

    # Check Directories
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path)
                print(f"Created missing directory: {dir_path}")
            except Exception as e:
                missing_items.append(f"Directory {dir_path} (creation failed: {e})")
        elif not os.path.isdir(dir_path):
             missing_items.append(f"Path exists but is not a directory: {dir_path}")

    # Check Student Details CSV
    student_details_dir = "./StudentDetails/"
    if os.path.exists(student_details_dir) and os.path.isdir(student_details_dir):
        if not os.path.isfile(studentdetail_path):
             try:
                 with open(studentdetail_path, "w", newline='') as f:
                     writer = csv.writer(f)
                     writer.writerow(["Id", "Name", "Email"])
                 print(f"Created missing student details file: {studentdetail_path}")
             except Exception as e:
                 missing_items.append(f"Student details file {studentdetail_path} (creation failed: {e})")
    # Don't add to missing_items if the directory itself was missing/failed creation

    if missing_items:
        error_message = "Application cannot start due to missing prerequisites:\n\n" + "\n".join(f"- {item}" for item in missing_items)
        print("ERROR:", error_message)
        text_to_speech("Application setup error. Check console.")
        # Show error in a simple Tkinter window if root isn't created yet
        temp_root = tk.Tk()
        temp_root.withdraw() # Hide the main window
        tkinter.messagebox.showerror("Startup Error", error_message)
        temp_root.destroy()
        return # Exit the application

    # --- Initialize Main Window ---
    root = tk.Tk()
    root.title("Face Recognition Attendance System")
    root.geometry("1280x720")
    root.resizable(False, False)
    root.configure(bg=bg_color)

    # --- Header Frame (for icon and title) ---
    header_frame = tk.Frame(root, bg=bg_color)
    header_frame.pack(pady=(30, 10)) # Add padding

    # --- Icon ---
    try:
        icon_image = Image.open(icon_path)
        # Resize icon if needed, e.g., icon_image = icon_image.resize((50, 50))
        icon_photo = ImageTk.PhotoImage(icon_image)
        icon_label = tk.Label(header_frame, image=icon_photo, bg=bg_color)
        icon_label.image = icon_photo # Keep reference
        icon_label.pack(side='left', padx=10)
    except Exception as e:
        print(f"Error loading icon: {e}")
        icon_label = tk.Label(header_frame, text="✔️", font=('Helvetica', 24, 'bold'), bg=bg_color, fg='#2ecc71') # Fallback text icon
        icon_label.pack(side='left', padx=10)


    # --- Main Title ---
    title_label = tk.Label(header_frame,
                           text="CLASS VISION",
                           font=('Helvetica', 36, 'bold'),
                           bg=bg_color,
                           fg=text_color)
    title_label.pack(side='left', padx=10)

    # --- Welcome Message ---
    welcome_label = tk.Label(root,
                           text="Welcome to Smart Attendance System",
                           font=('Helvetica', 20),
                           bg=bg_color,
                           fg=text_color)
    welcome_label.pack(pady=(10, 40))

    # --- Button Row 1 ---
    button_frame1 = tk.Frame(root, bg=bg_color)
    button_frame1.pack(pady=15)

    register_btn = tk.Button(button_frame1,
                            text="Register New Student",
                            command=safe_TakeImageUI, # Use wrapped function
                            font=('Helvetica', 12, 'bold'),
                            bg=button_blue, fg=text_color, width=25, height=2,
                            relief='flat', borderwidth=0)
    register_btn.pack(side='left', padx=15)

    attendance_btn = tk.Button(button_frame1,
                              text="Take Attendance",
                              command=safe_automatic_attedance, # Use wrapped function
                              font=('Helvetica', 12, 'bold'),
                              bg=button_blue, fg=text_color, width=25, height=2,
                              relief='flat', borderwidth=0)
    attendance_btn.pack(side='left', padx=15)

    view_btn = tk.Button(button_frame1,
                         text="View Attendance",
                         command=safe_view_attendance, # Use wrapped function
                         font=('Helvetica', 12, 'bold'),
                         bg=button_blue, fg=text_color, width=25, height=2,
                         relief='flat', borderwidth=0)
    view_btn.pack(side='left', padx=15)

    # --- Button Row 2 ---
    button_frame2 = tk.Frame(root, bg=bg_color)
    button_frame2.pack(pady=15)

    delete_btn = tk.Button(button_frame2,
                           text="Delete Stored Data",
                           command=safe_delete_stored_data, # Use wrapped function
                           font=('Helvetica', 12, 'bold'),
                           bg=button_red, fg=text_color, width=25, height=2,
                           relief='flat', borderwidth=0)
    delete_btn.pack()

    # --- Button Row 3 (Exit Button) ---
    button_frame3 = tk.Frame(root, bg=bg_color)
    button_frame3.pack(pady=15)

    exit_btn = tk.Button(button_frame3,
                         text="Exit",
                         command=root.destroy,
                         font=('Helvetica', 12, 'bold'),
                         bg=button_grey, fg=text_color, width=25, height=2,
                         relief='flat', borderwidth=0)
    exit_btn.pack()

    # --- Status Label (Ensure it's created and named for reliable access) ---
    status_label = tk.Label(root, text="", name='!label2', font=('Helvetica', 12), bg=bg_color, fg=text_color, wraplength=1000)
    status_label.pack(pady=(20, 10), fill='x', padx=20) # Pad and allow horizontal fill

    # Add this button to the main interface
    view_members_btn = tk.Button(root,
                                 text="View Class Members",
                                 command=view_all_members,
                                 font=('Helvetica', 12, 'bold'),
                                 bg=button_blue, fg=text_color, width=25, height=2,
                                 relief='flat', borderwidth=0)
    view_members_btn.pack(pady=15)

    text_to_speech("Welcome to Class Vision Attendance System")

    root.mainloop()


# ------------- Script Entry Point ------------- #
if __name__ == "__main__":
    # Initial checks are now inside main()
    main()
