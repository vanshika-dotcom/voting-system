# give_vote.py
from sklearn.neighbors import KNeighborsClassifier
import cv2, pickle, numpy as np, os, csv, time
from datetime import datetime
from win32com.client import Dispatch

def speak(text):
    speaker = Dispatch("SAPI.SpVoice")
    speaker.Speak(text)

# ---------- Setup ----------
os.makedirs("data", exist_ok=True)
video = cv2.VideoCapture(0)
facedetect = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

with open('data/names.pkl', 'rb') as f:
    LABELS = pickle.load(f)
with open('data/faces_data.pkl', 'rb') as f:
    FACES = pickle.load(f)

knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

imgBackground = cv2.imread("background.png")
COL_NAMES = ['NAME', 'VOTE', 'DATE', 'TIME']

# ---------- Check Voter ----------
def check_if_exists(value):
    try:
        with open("data/Votes.csv", "r") as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                if row and row[0] == value:
                    return True
    except FileNotFoundError:
        pass
    return False

# ---------- Voting Loop ----------
while True:
    ret, frame = video.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)
    output = None

    for (x, y, w, h) in faces:
        crop_img = frame[y:y+h, x:x+w]
        resized_img = cv2.resize(crop_img, (50, 50)).flatten().reshape(1, -1)
        output = knn.predict(resized_img)
        ts = time.time()
        date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
        timestamp = datetime.fromtimestamp(ts).strftime("%H:%M:%S")
        exist = os.path.isfile("data/Votes.csv")

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
        cv2.rectangle(frame, (x, y-40), (x+w, y), (50, 50, 255), -1)
        cv2.putText(frame, str(output[0]), (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    # Resize camera frame to fit the white box perfectly
    frame_resized = cv2.resize(frame, (480, 360))

# Place the frame exactly inside the white camera box
# (adjust these numbers slightly if needed depending on your background image alignment)
    imgBackground[220:220 + 360, 130:130 + 480] = frame_resized

# Display the final screen properly sized
    display = cv2.resize(imgBackground, (1366, 768))
    cv2.imshow('Voting Window', display)


    k = cv2.waitKey(1)

    if output is not None:
        if check_if_exists(output[0]):
            speak("YOU HAVE ALREADY VOTED")
            break

        vote = None
        if k == ord('1'):
            vote = "BJP"
        elif k == ord('2'):
            vote = "CONGRESS"
        elif k == ord('3'):
            vote = "AAP"
        elif k == ord('4'):
            vote = "NOTA"

        if vote:
            speak("YOUR VOTE HAS BEEN RECORDED")
            time.sleep(3)
            os.makedirs("data", exist_ok=True)
            write_header = not os.path.isfile("data/Votes.csv")
            with open("data/Votes.csv", "a", newline="") as csvfile:
                writer = csv.writer(csvfile)
                if write_header:
                    writer.writerow(COL_NAMES)
                writer.writerow([output[0], vote, date, timestamp])
            speak("THANK YOU FOR PARTICIPATING IN THE ELECTIONS")
            break

video.release()
cv2.destroyAllWindows()
