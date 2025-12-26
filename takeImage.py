import csv
import os, cv2
import numpy as np
import pandas as pd
import datetime
import time



# take Image of user
def TakeImage(
    haarcasecade_path,
    trainimage_path,
    enrollment_id,
    name,
    email,
    studentdetail_path,
    message_label,
    text_to_speech,
    detector
):
    # --- Input Validation ---
    if not enrollment_id or not name or not email:
        message_label.config(text="Error: Enrollment ID, Name, and Email are required.", fg="red")
        text_to_speech("Error: Enrollment ID, Name, and Email are required.")
        return

    if not enrollment_id.isdigit():
        message_label.config(text="Error: Enrollment ID must be a number.", fg="red")
        text_to_speech("Error: Enrollment ID must be a number.")
        return

    enrollment_id_int = int(enrollment_id)

    # --- Check for Duplicate ID --- >
    if os.path.isfile(studentdetail_path):
        try:
            df_students = pd.read_csv(studentdetail_path)
            if not df_students.empty and 'Id' in df_students.columns:
                if enrollment_id_int in df_students['Id'].values:
                     message_label.config(text=f"Error: ID {enrollment_id_int} already exists.", fg="red")
                     text_to_speech(f"Error: ID {enrollment_id_int} already exists.")
                     return
            elif 'Id' not in df_students.columns:
                 print(f"Warning: 'Id' column not found in {studentdetail_path} during duplicate check.")
        except Exception as e:
             print(f"Error reading {studentdetail_path} during duplicate check: {e}")
             # Optionally, inform the user or decide how to proceed
             # message_label.config(text="Error checking existing student details.", fg="red")
             # return
    # <--- End Check

    try:
        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            raise IOError("Cannot open webcam")

        # detector = cv2.CascadeClassifier(haarcasecade_path) # Detector is now passed in
        sampleNum = 0
        student_dir = os.path.join(trainimage_path, f"{enrollment_id_int}_{name}")
        os.makedirs(student_dir, exist_ok=True)

        message_label.config(text="Capturing images... Look at the camera.", fg="orange")
        text_to_speech("Capturing images... Look at the camera.")

        while True:
            ret, img = cam.read()
            if not ret:
                print("Failed to grab frame")
                break
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.3, 5)
            for x, y, w, h in faces:
                cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)
                # incrementing sample number
                sampleNum = sampleNum + 1
                # saving the captured face in the dataset folder TrainingImage
                img_path = os.path.join(student_dir, f"{name}_{enrollment_id_int}_{sampleNum}.jpg")
                cv2.imwrite(img_path, gray[y : y + h, x : x + w])
                # display the frame
                cv2.imshow("Taking Images... (Press 'q' to stop)", img)
            # wait for 100 miliseconds
            if cv2.waitKey(100) & 0xFF == ord("q"):
                break
            # break if the sample number is more than 60
            elif sampleNum > 60:
                break

        cam.release()
        cv2.destroyAllWindows()

        # Save student details to CSV
        row = [enrollment_id_int, name, email]
        # Check if file exists to determine if header is needed
        file_exists = os.path.isfile(studentdetail_path) and os.path.getsize(studentdetail_path) > 0
        with open(studentdetail_path, "a", newline='') as csvFile:
            writer = csv.writer(csvFile)
            if not file_exists:
                 writer.writerow(["Id", "Name", "Email"]) # Write header only if file is new/empty
            writer.writerow(row)

        res = f"Images Saved for ID : {enrollment_id_int} Name : {name}"
        message_label.config(text=res, fg="green")
        text_to_speech(res)

    except Exception as e:
        res = f"Error capturing images: {str(e)}"
        message_label.config(text=res, fg="red")
        text_to_speech(res)
        print(f"Error: {e}")
        if 'cam' in locals() and cam.isOpened():
            cam.release()
        cv2.destroyAllWindows()
