
# ============================================
# QORVETHYN - MAIN APPLICATION
# ============================================

# Import the settings from our config.py file.
# This allows the application to access its name,
# version, logo location, data folder and API key.
from config import (
    APP_NAME,
    APP_VERSION,
    LOGO_PATH,
    DATA_DIR,
    GEMINI_API_KEY
)


# ============================================
# STARTUP FUNCTION
# ============================================

# This function runs when we start Qorvethyn.
def start_qorvethyn():

    # Display the application name and version.
    print("=" * 40)
    print(f"  {APP_NAME}")
    print(f"  Version {APP_VERSION}")
    print("=" * 40)

    # Confirm that the application is starting.
    print("\nQorvethyn is starting...")

    # Check whether the logo exists in the assets folder.
    print(f"Logo found: {LOGO_PATH.exists()}")

    # Display the location where Qorvethyn will store its data.
    print(f"Data directory: {DATA_DIR}")

    # Check whether the Gemini API key loaded successfully.
    # We only display True or False, never the actual key.
    print(f"Gemini API key loaded: {bool(GEMINI_API_KEY)}")

    # Confirm that startup has completed.
    print("\nSystem initialised successfully.")


# ============================================
# APPLICATION ENTRY POINT
# ============================================

# This ensures the startup function runs when
# we launch this file directly using Python.
if __name__ == "__main__":
    start_qorvethyn()
