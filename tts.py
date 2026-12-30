import datetime
import os
import subprocess
import time
import urllib.parse
import webbrowser
import pyttsx3
import speech_recognition as sr

# Initialize Speech Engine
engine = pyttsx3.init("sapi5")

voices = engine.getProperty("voices")
if voices:
    engine.setProperty("voice", voices[0].id)

engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)


def speak(text):
    """Outputs assistant speech and prints text to console."""
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()


def listen():
    """Captures microphone input and converts speech to text."""
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 400
    recognizer.dynamic_energy_threshold = False
    recognizer.pause_threshold = 0.8

    with sr.Microphone() as source:
        print("\nListening for your command...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            print("Recognizing...")
            text = recognizer.recognize_google(audio, language="en-IN")
            print(f"You said: '{text}'")
            return text.lower().strip()
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except sr.RequestError:
            speak("Network error. Please check your internet connection.")
            return ""


def open_system_app(app_name):
    """Attempts to open local applications installed on Windows."""
    try:
        if "notepad" in app_name:
            speak("Opening Notepad.")
            os.system("notepad.exe")

        elif "calculator" in app_name or "calc" in app_name:
            speak("Opening Calculator.")
            subprocess.Popen("calc.exe")

        elif "cmd" in app_name or "command prompt" in app_name:
            speak("Opening Command Prompt.")
            os.system("start cmd")

        elif "paint" in app_name:
            speak("Opening MS Paint.")
            os.system("mspaint.exe")

        elif "file explorer" in app_name or "my computer" in app_name or "this pc" in app_name:
            speak("Opening File Explorer.")
            os.system("explorer")

        elif "task manager" in app_name:
            speak("Opening Task Manager.")
            os.system("taskmgr")

        elif "word" in app_name or "ms word" in app_name:
            speak("Opening Microsoft Word.")
            os.system("start winword")

        elif "excel" in app_name or "ms excel" in app_name:
            speak("Opening Microsoft Excel.")
            os.system("start excel")

        elif "powerpoint" in app_name or "ppt" in app_name:
            speak("Opening Microsoft PowerPoint.")
            os.system("start powerpnt")

        elif "chrome" in app_name:
            speak("Opening Google Chrome.")
            os.system("start chrome")

        elif "edge" in app_name:
            speak("Opening Microsoft Edge.")
            os.system("start msedge")

        else:
            # Generic opening attempt using start command
            cleaned_app = app_name.replace("open", "").replace("app", "").strip()
            speak(f"Trying to open {cleaned_app}.")
            os.system(f"start {cleaned_app}")

    except Exception as e:
        speak(f"Could not open application. Error: {str(e)}")


print("--- Assistant Ready ---")
speak("Assistant is online and ready.")

while True:
    command = listen()

    if not command:
        continue

    # 1. Play Song / YouTube Search
    if "song" in command or "play" in command:
        search_query = (
            command.replace("open", "")
            .replace("youtube", "")
            .replace("play", "")
            .strip()
        )
        if not search_query:
            search_query = "hindi songs"

        url = f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(search_query)}"
        webbrowser.open(url)
        time.sleep(0.5)
        speak(f"Playing {search_query} on YouTube.")

    # 2. YouTube Shorts
    elif "short" in command or "shorts" in command:
        webbrowser.open("https://www.youtube.com/shorts")
        time.sleep(0.5)
        speak("Opening YouTube Shorts.")

    # 3. YouTube Home
    elif "youtube" in command:
        webbrowser.open("https://www.youtube.com")
        time.sleep(0.5)
        speak("Opening YouTube.")

    # 4. Google Search Page
    elif "google" in command and "open google" in command:
        speak("Opening Google now.")
        webbrowser.open("https://www.google.com")

    # 5. Open System Applications
    elif "open" in command or any(app in command for app in ["notepad", "calculator", "paint", "cmd", "word", "excel", "chrome"]):
        open_system_app(command)

    # 6. Check Current Time
    elif "time" in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}")

    # 7. Exit / Stop Program
    elif any(word in command for word in ["exit", "stop", "quit", "bye"]):
        speak("Goodbye!")
        break

    else:
        print(f"No action matched for: '{command}'")