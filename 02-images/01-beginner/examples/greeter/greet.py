"""Print a greeting. The name comes from the arguments, the language from an environment variable."""

import os
import sys

GREETINGS = {"en": "Hello", "pt": "Olá", "es": "Hola"}

language = os.environ.get("GREETING_LANGUAGE", "en")
names = sys.argv[1:] or ["World"]
print(f"{GREETINGS.get(language, GREETINGS['en'])}, {' and '.join(names)}! (image version {os.environ['APP_VERSION']})")
