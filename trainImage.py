import csv
import os, cv2
import numpy as np
import pandas as pd
import datetime
import time
from PIL import ImageTk, Image


# Train Image
def TrainImage(haarcasecade_path, trainimage_path, trainimagelabel_path, message, text_to_speech, detector):
    try:
        # Check if training directory exists and has images
        if not os.path.exists(trainimage_path):
            res = "Training directory does not exist. Please register students first."
            message.configure(text=res)
            text_to_speech(res)
            return

        # Get list of student directories
        student_dirs = [d for d in os.listdir(trainimage_path) if os.path.isdir(os.path.join(trainimage_path, d))]
        if not student_dirs:
            res = "No student images found. Please register students first."
            message.configure(text=res)
            text_to_speech(res)
            return

        # Initialize face recognizer (detector is now passed in)
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        # detector = cv2.CascadeClassifier(haarcasecade_path) # No longer needed here

        # Get training data
        faces, Id = getImagesAndLables(trainimage_path, detector)
        
        if not faces:
            res = "No valid face images found. Please ensure images contain clear faces."
            message.configure(text=res)
            text_to_speech(res)
            return
            
        # Train the recognizer
        recognizer.train(faces, np.array(Id))
        recognizer.save(trainimagelabel_path)
        
        res = f"Successfully trained on {len(faces)} images from {len(student_dirs)} students"
        message.configure(text=res)
        text_to_speech(res)
        
    except Exception as e:
        res = f"Error during training: {str(e)}"
        message.configure(text=res)
        text_to_speech(res)


def getImagesAndLables(path, detector):
    # Get all student directories
    student_dirs = [os.path.join(path, d) for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))]
    
    # Get all image paths
    image_paths = []
    for student_dir in student_dirs:
        try:
            # Get enrollment number from directory name
            enrollment = os.path.basename(student_dir).split('_')[0]
            # Get all images in the student directory
            images = [os.path.join(student_dir, f) for f in os.listdir(student_dir) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            image_paths.extend(images)
        except:
            continue

    faces = []
    Ids = []
    
    for image_path in image_paths:
        try:
            # Open and convert image to grayscale
            pilImage = Image.open(image_path).convert("L")
            imageNp = np.array(pilImage, "uint8")
            
            # Get enrollment number from filename
            Id = int(os.path.basename(image_path).split('_')[1])
            
            # Detect faces in the image
            faces_detected = detector.detectMultiScale(imageNp)
            
            if len(faces_detected) > 0:
                (x, y, w, h) = faces_detected[0]
                face = imageNp[y:y+h, x:x+w]
                faces.append(face)
                Ids.append(Id)
        except Exception as e:
            print(f"Error processing image {image_path}: {str(e)}")
            continue
            
    return faces, Ids
