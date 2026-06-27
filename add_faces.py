# add_faces.py
import cv2
import os
import pickle
import numpy as np

# Create data folder if not present
os.makedirs('data', exist_ok=True)

video = cv2.VideoCapture(0)
facedetect = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

faces_data = []
names = []

name = input("Enter your name: ").strip().upper()
count = 0

print("Capturing face data... Please look at the camera 👀")

while True:
    ret, frame = video.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        crop_img = frame[y:y+h, x:x+w]
        resized_img = cv2.resize(crop_img, (50, 50))
        if len(faces_data) <= 100 and count % 5 == 0:
            faces_data.append(resized_img)
            names.append(name)
        count += 1
        cv2.putText(frame, f"Capturing {len(faces_data)}/100", (30, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

    cv2.imshow("Add Faces - Press ESC to Exit", frame)
    if cv2.waitKey(1) == 27 or len(faces_data) >= 100:  # ESC key or 100 samples
        break

video.release()
cv2.destroyAllWindows()

faces_data = np.asarray(faces_data)
faces_data = faces_data.reshape(len(faces_data), -1)

# Append new faces
if os.path.exists('data/faces_data.pkl'):
    with open('data/faces_data.pkl', 'rb') as f:
        old_faces = pickle.load(f)
    faces_data = np.append(old_faces, faces_data, axis=0)

if os.path.exists('data/names.pkl'):
    with open('data/names.pkl', 'rb') as f:
        old_names = pickle.load(f)
    names = old_names + names

# Save updated data
with open('data/faces_data.pkl', 'wb') as f:
    pickle.dump(faces_data, f)
with open('data/names.pkl', 'wb') as f:
    pickle.dump(names, f)

print(f"\n✅ Face data for '{name}' saved successfully!")
