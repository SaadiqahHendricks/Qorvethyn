
# ============================================
# QORVETHYN - CENTRAL CONFIGURATION
# ============================================

# Path helps Python work with folders and files
# without us having to manually type full paths.
from pathlib import Path

# Used to read private settings from the computer's environment.
import os

# Used to load settings from our .env file.
from dotenv import load_dotenv


# ============================================
# 1. PROJECT DIRECTORIES
# ============================================

# Find the main Qorvethyn project folder.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load private settings from the .env file
# located in the main project folder.
load_dotenv(BASE_DIR / ".env")

# Retrieve the Gemini API key without displaying it.
# The key stays outside our Python source code.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Define the folders we'll use throughout the project.
APP_DIR = BASE_DIR / "app"
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"


# ============================================
# 2. APPLICATION IDENTITY
# ============================================

# The name and version of our AI assistant.
APP_NAME = "QORVETHYN"
APP_VERSION = "0.1.0"

# Location of our official logo.
LOGO_PATH = ASSETS_DIR / "Logo.png"


# ============================================
# 3. BRAND COLOURS
# ============================================

# These are the official Qorvethyn brand colours.
# We'll use them later when building the interface.

COLORS = {
    "background": "#12060A",  # Void Garnet
    "flare": "#FF3B5C",       # Bright red accent
    "garnet": "#D4112F",      # Main garnet red
    "wine": "#9A0C26",        # Dark wine red
    "oxblood": "#5E0A1B",     # Deep red shade
    "rose_mist": "#FFE3E7",   # Pale text and highlights
}


# ============================================
# 4. APPLICATION SETTINGS
# ============================================

# DEBUG helps us identify problems while developing.
# We'll turn this off when preparing a production version.
DEBUG = True
