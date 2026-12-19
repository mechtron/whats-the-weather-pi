#!/usr/bin/env python3

import time
import logging
import threading

from gpiozero import (
    Button,
    PWMLED,
)
from signal import pause

from config import CHILD_NAME
from greeting import generate_greeting_text
from pi_rbg_led import (
    rainbow_on,
    rainbow_off,
    cleanup,
)
from text_to_speech import (
    generate_filepath,
    get_last_cached_greeting,
    is_cached_greeting,
    play_audio_file,
    say_this_text,
)

button = Button(21, pull_up=True, bounce_time=0.2) # light brown wire

# State-based button control
is_playing_audio = False


def button_push():
    global is_playing_audio
    
    # Prevent new button presses if audio is currently playing
    if is_playing_audio:
        logging.info("Button press ignored - audio is currently playing")
        return
    
    logging.info("%s pushed the button!", CHILD_NAME)
    rainbow_on()

    audio_file_path = generate_filepath()
    try:
        # Check for a recent cached greeting (up to 3 hours old)
        logging.info("Checking for cached greetings..")
        recent_cached_greeting = get_last_cached_greeting(max_age_seconds=3 * 60 * 60)
        if recent_cached_greeting:
            logging.info("Using recent cached greeting: %s", recent_cached_greeting)
            is_playing_audio = True
            play_audio_file(recent_cached_greeting)
        else:
            logging.info("No recent cached greeting found (<= 3 hours old), generating one on-demand")
            is_playing_audio = True
            if not say_this_text(generate_greeting_text()):
                raise RuntimeError("Could not generate a new greeting")
    except Exception as e:
        logging.error(f"Error during audio playback: {e}")
        fallback_path = get_last_cached_greeting(exclude_path=audio_file_path)
        if fallback_path:
            logging.warning(f"Playing last cached greeting instead: {fallback_path}")
            play_audio_file(fallback_path)
        else:
            logging.error("Could not generate a greeting and no cached one is available")
    finally:
        rainbow_off()
        is_playing_audio = False


def button_handler():
    """Wrapper function to run button_push in a separate thread"""
    thread = threading.Thread(target=button_push, daemon=True)
    thread.start()


def setup():
    logging.basicConfig(level=logging.INFO)
    button.when_pressed = button_handler
    logging.info("Sound Box initialized! Press the button to hear a personalized greeting.")


def main():
    try:
        setup()
        print("Sound box is running. Press CTRL+C to exit.")
        pause()
    except KeyboardInterrupt:
        print("\nExiting program")
    finally:
        button.close()
        cleanup()


if __name__ == "__main__":
    main()
