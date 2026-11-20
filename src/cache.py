#!/usr/bin/env python3

import datetime
import time
import logging
import os
import glob

from greeting import generate_greeting_text
from text_to_speech import (
    GREETING_CACHE_PATTERN,
    generate,
    generate_filepath,
    get_last_cached_greeting,
)


def cache_this_hours_greeting():
    logging.info("Caching this hours greeting..")
    filepath = generate_filepath()
    message = generate_greeting_text()
    if not generate(message, filepath):
        logging.warning(f"Could not cache greeting for this hour: {filepath}")


def clean_up_old_greetings():
    """Delete greetings older than 24 hours, but always retain the newest one."""
    logging.info("Cleaning up old messages..")
    current_time = time.time()
    max_age = 24 * 60 * 60  # 24 hours in seconds

    newest_greeting = get_last_cached_greeting()
    if newest_greeting and current_time - os.path.getmtime(newest_greeting) > max_age:
        logging.info(f"Keeping newest greeting as fallback despite its age: {newest_greeting}")

    for file_path in glob.glob(GREETING_CACHE_PATTERN):
        if file_path == newest_greeting:
            continue
        file_age = current_time - os.path.getmtime(file_path)
        if file_age > max_age:
            try:
                os.remove(file_path)
                logging.info(f"Deleted old greeting file: {file_path}")
            except OSError as e:
                logging.error(f"Error deleting file {file_path}: {e}")


def main():
    cache_this_hours_greeting()
    clean_up_old_greetings()


if __name__ == "__main__":
    main()
