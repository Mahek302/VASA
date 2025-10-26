import tkinter as tk
from tkinter import PhotoImage, filedialog, simpledialog
from PIL import Image, ImageTk, ImageSequence
import threading
import pyautogui
import pyttsx3
import speech_recognition as sr
import datetime
import cv2
from requests import get
import wikipedia
import webbrowser
import pywhatkit as kit
import sys
import time
import dlib
import numpy as np
from imutils import face_utils
import os

# === GUI Setup ===
root = tk.Tk()
root.title("VASA 1.0")
root.geometry("900x900")
root.configure(bg="#0f0f1c")

main_frame = tk.Frame(root, bg="#0f0f1c")
main_frame.pack(fill="both", expand=True, padx=5, pady=5)

output_box = tk.Text(main_frame, height=30, width=40, font=("Consolas", 9), bg="#0f0f1c", fg="white")
output_box.pack(side=tk.LEFT, padx=5, pady=5, fill="both", expand=True)

gif_label = tk.Label(main_frame, bg="#0f0f1c")
gif_label.pack(side=tk.RIGHT, padx=5, pady=5)


def display_output(message):
    output_box.insert(tk.END, message + "\n")
    output_box.see(tk.END)
    print(message)


def speak(audio):
    """Initialize TTS engine and speak each time"""
    print(f"VASA: {audio}")
    display_output(f"VASA: {audio}")
    try:
        # Initialize TTS engine each time
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')

        # Set properties
        engine.setProperty('rate', 250)
        if voices:
            engine.setProperty('voice', voices[0].id)

        # Speak
        engine.say(audio)
        engine.runAndWait()

        # Clean up
        engine.stop()
        del engine
    except Exception as e:
        print(f"TTS Error: {e}")


def wish():
    hour = int(datetime.datetime.now().hour)
    if hour < 12:
        speak("Good morning boss")
    elif hour < 18:
        speak("Good afternoon boss")
    else:
        speak("Good evening boss")
    speak("I am VASA sir. Please tell me how can I help you?")


def takecommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        display_output("Listening...")
        r.pause_threshold = 1

        try:
            audio = r.listen(source, timeout=10, phrase_time_limit=7)
        except sr.WaitTimeoutError:
            speak("Microphone timeout. Try again.")
            return "none"

        try:
            display_output("Recognizing...")
            query = r.recognize_wit(audio, key="KH2RQBM5SF5FN6NDOQXQPHRBZI57MNAK")
            display_output(f"User said: {query}")
        except sr.UnknownValueError:
            speak("Sorry, I did not understand that.")
            return "none"
        except sr.RequestError as e:
            speak(f"Could not request results from Wit.ai; {e}")
            return "none"
        except Exception as e:
            display_output(f"Error: {e}")
            speak("Some error occurred while recognizing.")
            return "none"

    return query


def listen_and_process():
    """This function combines listening and processing"""
    query = takecommand()
    if query != "none":
        process_command(query)


def process_command(query):
    try:
        query = query.lower()

        # --- Application Shortcuts ---
        if "open note pad" in query or "open notepad" in query:
            speak("Opening Notepad")
            os.startfile("C:\\Windows\\notepad.exe")

        elif "open command" in query or "open cmd" in query:
            speak("Opening Command Prompt")
            os.system("start cmd")

        elif "open camera" in query:
            speak("Opening Camera")
            cap = cv2.VideoCapture(0)
            while True:
                ret, img = cap.read()
                cv2.imshow('Webcam', img)
                if cv2.waitKey(1) == 27:  # ESC key to exit
                    break
            cap.release()
            cv2.destroyAllWindows()

        elif "switch window" in query:
            speak("Switching window")
            pyautogui.keyDown("alt")
            pyautogui.press("tab")
            time.sleep(1)
            pyautogui.keyUp("alt")

        # --- Entertainment & Media ---
        elif "play music" in query:
            try:
                music_dir = "C:\\music"
                songs = os.listdir(music_dir)
                if songs:
                    speak("Playing music")
                    os.startfile(os.path.join(music_dir, songs[0]))
                else:
                    speak("No songs found in your music folder")
            except Exception as e:
                speak("Unable to play music")
                display_output(f"Error: {str(e)}")

        elif "wikipedia" in query:
            speak("Searching Wikipedia...")
            query = query.replace("wikipedia", "")
            try:
                results = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia")
                speak(results)
            except Exception:
                speak("No matching results found on Wikipedia.")

        elif "open youtube" in query:
            speak("What should I play on YouTube?")
            song = takecommand()
            if song != "none":
                kit.playonyt(song)
        elif "open talk wise" in query:
            import subprocess
            import os

            bat_file = r"C:\Users\ayaan\OneDrive\Desktop\run_flutter_app.bat"

            try:
                subprocess.Popen(bat_file, shell=True)
                print("Launching Flutter app...")
            except Exception as e:
                print(f"Error: {e}")


        elif "open google" in query:
            speak("What should I search on Google?")
            search = takecommand()
            if search != "none":
                webbrowser.open(f"https://www.google.com/search?q={search}")

        elif "open instagram" in query:
            speak("Opening Instagram")
            webbrowser.open("https://www.instagram.com")

        # --- System Information & Control ---
        elif "ip address" in query:
            try:
                ip = get('https://api.ipify.org').text
                speak(f"Your IP address is {ip}")
            except:
                speak("Unable to fetch IP address right now.")

        elif "shut down" in query:
            speak("Shutting down the system in 5 seconds")
            os.system("shutdown /s /t 5")

        elif "restart" in query:
            speak("Restarting the system in 5 seconds")
            os.system("shutdown /r /t 5")

        elif "sleep" in query:
            speak("Putting system to sleep")
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

        # --- Face Recognition Commands ---
        elif "register face" in query or "create user" in query:
            speak("Please use the Create User button to register your face")

        elif "train model" in query or "train face" in query:
            speak("Training the face recognition model")
            threading.Thread(target=train_model, daemon=True).start()

        elif "unlock" in query or "face unlock" in query:
            speak("Starting face recognition unlock")
            success = unlock_vasa()
            if not success:
                speak("Authentication failed. Application will close.")
                display_output("Authentication failed. Closing application.")
                time.sleep(2)
                root.quit()
                sys.exit()

        # --- Exit ---
        elif "no thanks" in query or "exit" in query or "quit" in query:
            speak("Thanks for using me sir. Have a good day.")
            root.quit()
            sys.exit()

        else:
            speak("Sorry, I don't know how to do that yet.")

    except Exception as e:
        speak("An error occurred while processing your command.")
        display_output(f"Exception in process_command: {str(e)}")


# === Face Operations ===
def collect_faces(user_id):
    detector = dlib.get_frontal_face_detector()

    # Check if the shape predictor file exists
    if not os.path.exists("shape_predictor_68_face_landmarks.dat"):
        speak("Face landmark file not found. Please download shape_predictor_68_face_landmarks.dat")
        display_output("Error: shape_predictor_68_face_landmarks.dat not found")
        return

    predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

    def preprocess_face(face_img):
        ycrcb = cv2.cvtColor(face_img, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        y_eq = clahe.apply(y)
        ycrcb_eq = cv2.merge((y_eq, cr, cb))
        face_eq = cv2.cvtColor(ycrcb_eq, cv2.COLOR_YCrCb2BGR)
        return face_eq

    def align_face(image, rect):
        shape = predictor(image, rect)
        shape_np = face_utils.shape_to_np(shape)
        left_eye = shape_np[36:42]
        right_eye = shape_np[42:48]
        left_eye_center = left_eye.mean(axis=0).astype("int")
        right_eye_center = right_eye.mean(axis=0).astype("int")
        dy = right_eye_center[1] - left_eye_center[1]
        dx = right_eye_center[0] - left_eye_center[0]
        angle = np.degrees(np.arctan2(dy, dx)) - 180
        eyes_center = (
            int((left_eye_center[0] + right_eye_center[0]) // 2),
            int((left_eye_center[1] + right_eye_center[1]) // 2)
        )
        M = cv2.getRotationMatrix2D(eyes_center, angle, 1)
        aligned = cv2.warpAffine(image, M, (image.shape[1], image.shape[0]))
        x, y, w, h = rect.left(), rect.top(), rect.width(), rect.height()
        cropped = aligned[y:y + h, x:x + w]
        return cropped

    cam = cv2.VideoCapture(0)
    count = 0
    if not os.path.exists("dataset"):
        os.makedirs("dataset")
    speak("Look at the camera to register your face.")
    display_output("Face registration started. Look at the camera.")

    while True:
        ret, frame = cam.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rects = detector(gray, 1)
        for rect in rects:
            aligned_face = align_face(frame, rect)
            processed_face = preprocess_face(aligned_face)
            count += 1
            cv2.imwrite(f"dataset/User.{user_id}.{count}.jpg", processed_face)
            cv2.rectangle(frame, (rect.left(), rect.top()), (rect.right(), rect.bottom()), (0, 255, 0), 2)
            cv2.putText(frame, f"Captured: {count}/30", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Register Face", frame)
        if cv2.waitKey(1) & 0xFF == 27 or count >= 30:
            break
    cam.release()
    cv2.destroyAllWindows()
    speak("Face registration completed.")
    display_output(f"Face registration completed. {count} images captured.")


def create_user():
    user_id = simpledialog.askstring("Input", "Enter user ID:", parent=root)
    if not user_id:
        speak("User ID was not provided.")
        return

    threading.Thread(target=collect_faces, args=(user_id,), daemon=True).start()


def train_model():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    path = 'dataset'

    def preprocess_face(face_img):
        ycrcb = cv2.cvtColor(face_img, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        y_eq = clahe.apply(y)
        ycrcb_eq = cv2.merge((y_eq, cr, cb))
        face_eq = cv2.cvtColor(ycrcb_eq, cv2.COLOR_YCrCb2BGR)
        return face_eq

    def getImagesAndLabels(path):
        imagePaths = [os.path.join(path, f) for f in os.listdir(path)]
        faceSamples = []
        ids = []
        for imagePath in imagePaths:
            img = cv2.imread(imagePath)
            if img is None:
                continue
            proc = preprocess_face(img)
            gray = cv2.cvtColor(proc, cv2.COLOR_BGR2GRAY)
            id = int(os.path.split(imagePath)[-1].split(".")[1])
            faceSamples.append(gray)
            ids.append(id)
        return faceSamples, ids

    try:
        if not os.path.exists(path) or len(os.listdir(path)) == 0:
            speak("No face dataset found. Please create users first.")
            return

        faces, ids = getImagesAndLabels(path)
        if len(faces) == 0:
            speak("No valid faces found in dataset.")
            return

        recognizer.train(faces, np.array(ids))
        if not os.path.exists('trainer'):
            os.makedirs('trainer')
        recognizer.write('trainer/trainer.yml')
        speak("Model trained and saved successfully.")
        display_output("Model trained successfully.")
    except Exception as e:
        speak(f"Training failed: {e}")
        display_output(f"Training error: {e}")


def unlock_vasa():
    def preprocess_face(face_img):
        ycrcb = cv2.cvtColor(face_img, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        y_eq = clahe.apply(y)
        ycrcb_eq = cv2.merge((y_eq, cr, cb))
        face_eq = cv2.cvtColor(ycrcb_eq, cv2.COLOR_YCrCb2BGR)
        return face_eq

    # Check if trained model exists
    if not os.path.exists('trainer/trainer.yml'):
        speak("No trained model found. Please train the model first.")
        display_output("Error: No trained model found")
        return False

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read('trainer/trainer.yml')

    # Check if cascade file exists
    if not os.path.exists('haarcascade_frontalface_default.xml'):
        speak("Face detection file not found. Please download haarcascade_frontalface_default.xml")
        display_output("Error: haarcascade_frontalface_default.xml not found")
        return False

    faceCascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
    cam = cv2.VideoCapture(0)
    speak("Face recognition started. Please look at the camera.")
    display_output("Face recognition started. Please look at the camera.")
    matches = 0
    attempts = 15
    frame_count = 0
    start_time = time.time()

    while frame_count < attempts and (time.time() - start_time) < 20:
        ret, img = cam.read()
        if not ret:
            break
        processed = preprocess_face(img)
        gray = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(gray, 1.2, 5)
        for (x, y, w, h) in faces:
            id, confidence = recognizer.predict(gray[y:y + h, x:x + w])
            if confidence < 70:
                name = f"User {id}"
                matches += 1
            else:
                name = "Unknown"
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(img, f"{name} ({confidence:.1f})", (x + 5, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (255, 255, 255), 2)
        cv2.imshow('Unlock VASA', img)
        if cv2.waitKey(10) & 0xff == 27:
            break
        frame_count += 1

    cam.release()
    cv2.destroyAllWindows()

    if matches > attempts * 0.7:
        speak("Authentication successful. Welcome back.")
        display_output("Authentication successful!")
        wish()  # Greet the user after successful unlock
        return True
    else:
        speak("Face not recognized or unauthorized. Access denied.")
        display_output("Authentication failed.")
        return False


# === Animate GIF ===
def animate_gif(path):
    try:
        img = Image.open(path)
        frames = [ImageTk.PhotoImage(frame.copy().convert("RGBA")) for frame in ImageSequence.Iterator(img)]

        def update(ind):
            frame = frames[ind % len(frames)]
            gif_label.configure(image=frame)
            root.after(100, update, ind + 1)

        update(0)
    except Exception as e:
        display_output(f"GIF Error: {e}")


# Try to load the GIF
try:
    animate_gif("vasa.gif")
except:
    display_output("Could not load GIF")

# === Buttons ===
btn_frame = tk.Frame(root, bg="#0f0f1c")
btn_frame.pack(pady=5)

# Fixed: Now calls listen_and_process which includes process_command
start_btn = tk.Button(btn_frame, text="Listen Now", font=("Helvetica", 10), bg="#333", fg="white", width=18,
                      command=lambda: threading.Thread(target=listen_and_process, daemon=True).start())
start_btn.pack(side=tk.LEFT, padx=10)

quit_btn = tk.Button(btn_frame, text="Quit", font=("Helvetica", 10), bg="#333", fg="white", width=18,
                     command=lambda: [root.quit(), sys.exit()])
quit_btn.pack(side=tk.LEFT, padx=10)

# Face recognition buttons
create_user_btn = tk.Button(
    btn_frame,
    text="Create User",
    font=("Helvetica", 10),
    bg="#333", fg="white",
    width=18,
    command=lambda: create_user()
)
create_user_btn.pack(side=tk.LEFT, padx=10)

train_model_btn = tk.Button(
    btn_frame,
    text="Train Model",
    font=("Helvetica", 10),
    bg="#333", fg="white",
    width=18,
    command=lambda: threading.Thread(target=train_model, daemon=True).start()
)
train_model_btn.pack(side=tk.LEFT, padx=10)

unlock_btn = tk.Button(
    btn_frame,
    text="Unlock VASA",
    font=("Helvetica", 10),
    bg="#333", fg="white",
    width=18,
    command=lambda: threading.Thread(target=unlock_vasa_gui, daemon=True).start()
)
unlock_btn.pack(side=tk.LEFT, padx=10)


def unlock_vasa_gui():
    """Wrapper function for GUI unlock button that handles app closure on failure"""
    success = unlock_vasa()
    if not success:
        speak("Authentication failed. Application will close.")
        display_output("Authentication failed. Closing application.")
        time.sleep(2)
        root.quit()
        sys.exit()


# === Title ===
title = tk.Label(root, text="VASA 1.0", font=("Helvetica", 20), fg="white", bg="#0f0f1c")
title.pack(pady=5)


# === Auto-unlock on startup ===
def auto_unlock():
    """Auto-unlock when the application starts - closes app on failure"""
    display_output("Starting face recognition unlock...")
    success = unlock_vasa()
    if not success:
        speak("Authentication failed. Application will close.")
        display_output("Authentication failed. Closing application.")
        time.sleep(2)
        root.quit()
        sys.exit()


# Start auto-unlock after a short delay to let GUI load
root.after(1000, auto_unlock)

# === Mainloop ===
try:
    root.mainloop()
except Exception as e:
    print(f"Application error: {e}")
    sys.exit()