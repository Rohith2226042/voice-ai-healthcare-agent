import whisper
import pyttsx3

# Load whisper model
model = whisper.load_model("base")

# Initialize voice engine
engine = pyttsx3.init()


def speech_to_text(audio_path):

    result = model.transcribe(audio_path)

    return result["text"]


def text_to_speech(text):

    output_file = "response.mp3"

    engine.save_to_file(text, output_file)

    engine.runAndWait()

    return output_file