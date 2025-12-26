#!/usr/bin/env python
# coding: utf-8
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
import tkinter.ttk as tkk
import tkinter.font as font

haarcasecade_path = "haarcascade_frontalface_default.xml"
trainimagelabel_path = (
    "TrainingImageLabel\\Trainner.yml"
)
trainimage_path = "TrainingImage"
studentdetail_path = (
    "StudentDetails\\studentdetails.csv"
)
attendance_path = "Attendance"

def subject_attendance(subject, haarcasecade_path, trainimagelabel_path, studentdetail_path, attendance_path, message_label, text_to_speech, detector):
    # Check if subject is entered
    if not subject:
        message_label.config(text="Error: Please enter the subject name.", fg="red")
        text_to_speech("Error: Please enter the subject name.")
        return

    # Check if model and details exist
    if not os.path.isfile(trainimagelabel_path):
        message_label.config(text="Error: Trained model not found. Please train images first.", fg="red")
        text_to_speech("Error: Trained model not found. Please train images first.")
        return
    if not os.path.isfile(studentdetail_path):
        message_label.config(text="Error: Student details file not found.", fg="red")
        text_to_speech("Error: Student details file not found.")
        return

    final_status_message = "Attendance process started."
    final_status_color = "orange"
    speak_message = None

    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(trainimagelabel_path)
        # detector = cv2.CascadeClassifier(haarcasecade_path) # Detector passed in
        df = pd.read_csv(studentdetail_path)
        # --- Check if 'Id' column exists --- >
        if 'Id' not in df.columns:
            message_label.config(text=f"Error: Column 'Id' not found in {studentdetail_path}. Please delete data and re-register.", fg="red")
            text_to_speech("Error: Student details file has incorrect format. Please delete stored data and re-register students.")
            return
        # <--- End Check
        cam = cv2.VideoCapture(0)
        font = cv2.FONT_HERSHEY_SIMPLEX
        col_names = ["Id", "Name", "Date", "Time"]
        attendance = pd.DataFrame(columns=col_names)

        attendance_filename = os.path.join(attendance_path, f"{subject}_{datetime.date.today()}.csv")

        # Read existing attendance for the day if it exists
        existing_ids = set()
        if os.path.isfile(attendance_filename):
            try:
                existing_attendance_df = pd.read_csv(attendance_filename)
                # Check if DataFrame is not empty and 'Id' column exists
                if not existing_attendance_df.empty and 'Id' in existing_attendance_df.columns:
                    try:
                        # Attempt to convert 'Id' column to integers, coercing errors to NaN and dropping them
                        valid_ids = pd.to_numeric(existing_attendance_df['Id'], errors='coerce').dropna()
                        existing_ids = set(valid_ids.astype(int))
                        if len(valid_ids) < len(existing_attendance_df['Id']):
                            print(f"Warning: Some non-integer or missing IDs found in {attendance_filename} and were ignored.")
                    except Exception as e:
                         print(f"Warning: Could not process 'Id' column in {attendance_filename}. Error: {e}")
                else:
                    print(f"Attendance file {attendance_filename} found but is empty or missing 'Id' column.")

            except pd.errors.EmptyDataError:
                 print(f"Attendance file {attendance_filename} is empty.") # Ok if empty
            except Exception as e:
                print(f"Error reading existing attendance file {attendance_filename}: {e}")
                final_status_message = f"Error reading existing attendance: {e}"
                final_status_color = "red"
                speak_message = "Error reading existing attendance."
                # Update label and speak AFTER loop/error handling
                safe_update_label(message_label, final_status_message, final_status_color)
                if speak_message: text_to_speech(speak_message)
                # Ensure camera is released if opened
                if 'cam' in locals() and cam.isOpened(): cam.release()
                cv2.destroyAllWindows()
                return

        # Initial status before loop
        # Use direct config update with try-except for robustness
        try:
            if message_label and message_label.winfo_exists():
                 message_label.config(text="Taking attendance... Look at the camera.", fg="orange")
            else:
                print("Initial status: Message label does not exist.")
        except Exception as label_e:
            print(f"Error setting initial status label: {label_e}")

        text_to_speech("Taking attendance. Look at the camera.") # Speak only once before loop

        # Initialize a flag to track if the message has been spoken
        message_spoken = False

        while True:
            ret, im = cam.read()
            if not ret:
                 print("Failed to grab frame for attendance")
                 break
            gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.2, 5)
            recognized_this_frame = False # Flag to check if any known face was seen

            for x, y, w, h in faces:
                cv2.rectangle(im, (x, y), (x + w, y + h), (225, 0, 0), 2)
                Id, conf = recognizer.predict(gray[y : y + h, x : x + w])

                tt = "Unknown" # Default text
                student_name = None

                if conf < 60:  # Lower threshold for more stringent recognition
                    student_info = df.loc[df["Id"] == Id]
                    if not student_info.empty:
                        student_name = student_info["Name"].values[0]
                        tt = str(Id) + "-" + student_name
                        recognized_this_frame = True

                        # Check if attendance already marked for this ID today
                        if Id not in existing_ids:
                            ts = time.time()
                            date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
                            timeStamp = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
                            attendance.loc[len(attendance)] = [Id, student_name, date, timeStamp]
                            existing_ids.add(Id)  # Add to set to prevent re-marking
                            print(f"Attendance marked for {Id} - {student_name}")
                            # Notify user
                            if not message_spoken:
                                text_to_speech(f"Attendance recorded for {student_name}.")
                                message_spoken = True
                            # Stop the loop after recording
                            break
                        else:
                            # Notify user that attendance is already taken
                            if not message_spoken:
                                text_to_speech(f"Attendance already taken for {student_name} today.")
                                message_spoken = True
                # else: # If conf >= 70, it remains Unknown

                # Save unknown face image (optional, consider performance impact)
                # if conf > 75:
                #    # ... (save unknown image logic) ...

                cv2.putText(im, str(tt), (x, y + h), font, 1, (255, 255, 255), 2)

            # Add timestamp to frame
            cv2.putText(im, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), (10, im.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)
            cv2.imshow("Taking Attendance - Press 'q' to Exit", im)

            # --- Check for exit key --- #
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                print("'q' pressed, exiting attendance loop.")
                break
            # Add a small delay to prevent high CPU usage if needed
            # time.sleep(0.01)

        # --- Loop Finished --- #
        cam.release()
        cv2.destroyAllWindows()

        # Save new attendance records (outside the loop)
        if not attendance.empty:
            attendance = attendance.drop_duplicates(["Id"], keep="first")
            print("\nFinal Attendance Records to be Saved:")
            print(attendance)
            try:
                 # Use mode 'a' (append) and header=False if file exists
                 attendance.to_csv(attendance_filename, mode='a', header=not os.path.isfile(attendance_filename) or os.path.getsize(attendance_filename) == 0, index=False)
                 final_status_message = f"Attendance saved to {attendance_filename}"
                 final_status_color = "green"
                 speak_message = "Attendance saved successfully."
            except Exception as e:
                 print(f"Error saving attendance file: {e}")
                 final_status_message = f"Error saving attendance: {e}"
                 final_status_color = "red"
                 speak_message = "Error saving attendance."
        else:
            final_status_message = "No new attendance records to save."
            final_status_color = "orange"
            speak_message = "No new attendance records to save."

    except FileNotFoundError as fnf_error:
        final_status_message = f"Error: Required file not found - {fnf_error}"
        final_status_color = "red"
        speak_message = f"Error: Required file not found."
        print(f"File Not Found Error: {fnf_error}")
    except Exception as e:
        final_status_message = f"Error taking attendance: {str(e)}"
        final_status_color = "red"
        speak_message = "Error taking attendance."
        print(f"Attendance Error: {e}")
        # Ensure camera is released if an error occurred before the normal release point
        if 'cam' in locals() and cam.isOpened():
            try:
                cam.release()
                cv2.destroyAllWindows()
            except Exception as cv_err:
                print(f"Error closing camera/windows on exception: {cv_err}")

    # --- Final Update (after loop and error handling) --- #
    # Use direct config update with try-except
    try:
        if message_label and message_label.winfo_exists():
            message_label.config(text=final_status_message, fg=final_status_color)
        else:
            print(f"Final update: Message label does not exist. Status: {final_status_message}")
    except tk.TclError as e:
         print(f"TclError updating final message label: {e}. Status: {final_status_message}")
    except Exception as e:
         print(f"Error updating final message label: {e}. Status: {final_status_message}")

    # Speak the final message if one was set
    if speak_message:
        try:
             text_to_speech(speak_message)
        except Exception as tts_e:
            print(f"Error during final text-to-speech: {tts_e}")
