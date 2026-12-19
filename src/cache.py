#!/usr/bin/env python3

import glob
import logging
import os
import sys
import time

from greeting import generate_greeting_text
from text_to_speech import (
    GREETING_CACHE_PATTERN,
    generate,
    generate_filepath,
    get_last_cached_greeting,
)


def cache_this_hours_greeting():
    filepath = generate_filepath()
    logging.info("Cache run: generating greeting for %s", filepath)
    try:
        message = generate_greeting_text()
    except Exception:
        logging.exception("Cache run FAILED: could not generate greeting text for %s", filepath)
        return False

    if not generate(message, filepath):
        logging.error("Cache run FAILED: could not generate audio for %s", filepath)
        return False

    logging.info("Cache run SUCCESS: cached greeting at %s", filepath)
    return True


def clean_up_old_greetings():
    """Delete greetings older than 24 hours, but always retain the newest one."""
    logging.info("Cache cleanup: checking for greetings older than 24 hours")
    current_time = time.time()
    max_age = 24 * 60 * 60  # 24 hours in seconds

    newest_greeting = get_last_cached_greeting()
    if newest_greeting and current_time - os.path.getmtime(newest_greeting) > max_age:
        logging.info("Cache cleanup: keeping newest greeting as fallback despite age: %s", newest_greeting)

    deleted = 0
    for file_path in glob.glob(GREETING_CACHE_PATTERN):
        if file_path == newest_greeting:
            continue
        file_age = current_time - os.path.getmtime(file_path)
        if file_age > max_age:
            try:
                os.remove(file_path)
                deleted += 1
                logging.info("Cache cleanup: deleted old greeting file: %s", file_path)
            except OSError:
                logging.exception("Cache cleanup: error deleting file %s", file_path)
    logging.info("Cache cleanup: finished (deleted %d file(s))", deleted)


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logging.info("=== Cache run started ===")
    generation_success = False
    try:
        generation_success = cache_this_hours_greeting()
        try:
            clean_up_old_greetings()
        except Exception:
            logging.exception("Cache cleanup FAILED: unexpected error")
    except Exception:
        logging.exception("Cache run FAILED: unexpected error")
    finally:
        logging.info(
            "=== Cache run finished (generation=%s) ===",
            "SUCCESS" if generation_success else "FAILED",
        )

    if not generation_success:
        sys.exit(1)


if __name__ == "__main__":
    main()
