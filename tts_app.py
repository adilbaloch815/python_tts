"""Interactive text-to-speech app using pyttsx3.

Features:
- Speak user-provided text
- Adjust speech rate, volume, and voice
- Save spoken text to an audio file
"""

from __future__ import annotations

from pathlib import Path

import pyttsx3


def list_voices(engine: pyttsx3.Engine) -> list:
    """Print available voices and return them."""
    voices = engine.getProperty("voices")
    print("\nAvailable voices:")
    for index, voice in enumerate(voices):
        languages = getattr(voice, "languages", [])
        language_labels = []
        for language in languages:
            if isinstance(language, bytes):
                language_labels.append(language.decode(errors="ignore"))
            else:
                language_labels.append(str(language))

        language_text = ", ".join(language_labels) if language_labels else "N/A"
        print(
            f"  [{index}] {voice.name} | id={voice.id} | languages={language_text}"
        )
    print()
    return voices


def ask_float(prompt: str, minimum: float, maximum: float, current: float) -> float:
    """Prompt for a float value in range; return current if blank."""
    while True:
        raw = input(f"{prompt} ({minimum}-{maximum}) [current: {current}]: ").strip()
        if raw == "":
            return current

        try:
            value = float(raw)
        except ValueError:
            print("Please enter a numeric value.")
            continue

        if not minimum <= value <= maximum:
            print(f"Value must be between {minimum} and {maximum}.")
            continue

        return value


def ask_int(prompt: str, minimum: int, maximum: int, current: int) -> int:
    """Prompt for an integer value in range; return current if blank."""
    while True:
        raw = input(f"{prompt} ({minimum}-{maximum}) [current: {current}]: ").strip()
        if raw == "":
            return current

        try:
            value = int(raw)
        except ValueError:
            print("Please enter an integer value.")
            continue

        if not minimum <= value <= maximum:
            print(f"Value must be between {minimum} and {maximum}.")
            continue

        return value


def choose_voice(engine: pyttsx3.Engine) -> None:
    """Allow user to choose one of the available engine voices."""
    voices = list_voices(engine)
    if not voices:
        print("No voices found.")
        return

    current_voice_id = engine.getProperty("voice")
    current_index = next(
        (index for index, voice in enumerate(voices) if voice.id == current_voice_id),
        0,
    )

    while True:
        raw = input(f"Choose voice index [current: {current_index}] (blank to keep): ").strip()
        if raw == "":
            print("Voice unchanged.")
            return

        try:
            choice = int(raw)
        except ValueError:
            print("Please enter a valid index.")
            continue

        if not 0 <= choice < len(voices):
            print("Index out of range.")
            continue

        engine.setProperty("voice", voices[choice].id)
        print(f"Voice set to: {voices[choice].name}")
        return


def get_multiline_text() -> str:
    """Read text from user until an empty line is entered."""
    print("\nEnter text to speak. Press Enter on an empty line when done:")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    return "\n".join(lines).strip()


def save_to_file(engine: pyttsx3.Engine, text: str) -> None:
    """Save provided text to audio file using current voice settings."""
    if not text:
        print("No text entered. Nothing to save.")
        return

    destination = input("Output filename (e.g., output.mp3 or output.wav): ").strip()
    if not destination:
        print("Save cancelled.")
        return

    path = Path(destination).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    engine.save_to_file(text, str(path))
    engine.runAndWait()
    print(f"Saved speech to: {path}")


def speak_text(engine: pyttsx3.Engine, text: str) -> None:
    """Speak text out loud."""
    if not text:
        print("No text entered. Nothing to speak.")
        return

    engine.say(text)
    engine.runAndWait()


def print_menu() -> None:
    print(
        """
=== Python TTS (pyttsx3) ===
1) Enter text
2) Speak text
3) Save text to file
4) Set speed (rate)
5) Set volume
6) Choose voice
7) Show current settings
0) Exit
"""
    )


def show_settings(engine: pyttsx3.Engine) -> None:
    rate = engine.getProperty("rate")
    volume = engine.getProperty("volume")
    voice_id = engine.getProperty("voice")
    voices = engine.getProperty("voices")
    voice_name = next((voice.name for voice in voices if voice.id == voice_id), voice_id)

    print("\nCurrent settings:")
    print(f"  Speed (rate): {rate}")
    print(f"  Volume: {volume}")
    print(f"  Voice: {voice_name} ({voice_id})\n")


def main() -> int:
    try:
        engine = pyttsx3.init()
    except Exception as exc:  # noqa: BLE001
        print(f"Could not initialize pyttsx3: {exc}")
        print("Make sure pyttsx3 and an audio driver are installed.")
        return 1

    text_buffer = ""

    while True:
        print_menu()
        choice = input("Select an option: ").strip()

        if choice == "1":
            text_buffer = get_multiline_text()
            print("Text updated." if text_buffer else "Text buffer is empty.")
        elif choice == "2":
            speak_text(engine, text_buffer)
        elif choice == "3":
            save_to_file(engine, text_buffer)
        elif choice == "4":
            current_rate = int(engine.getProperty("rate"))
            new_rate = ask_int("Enter new rate", 50, 400, current_rate)
            engine.setProperty("rate", new_rate)
            print(f"Rate set to {new_rate}.")
        elif choice == "5":
            current_volume = float(engine.getProperty("volume"))
            new_volume = ask_float("Enter new volume", 0.0, 1.0, current_volume)
            engine.setProperty("volume", new_volume)
            print(f"Volume set to {new_volume}.")
        elif choice == "6":
            choose_voice(engine)
        elif choice == "7":
            show_settings(engine)
        elif choice == "0":
            print("Goodbye!")
            return 0
        else:
            print("Invalid option. Please choose from the menu.")


if __name__ == "__main__":
    raise SystemExit(main())
