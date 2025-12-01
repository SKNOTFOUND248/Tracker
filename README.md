# Phone Number Tracker

This is a Python application that tracks the location (Country/Region) and Carrier of a phone number.

## Features
- **Modern GUI**: Built with CustomTkinter.
- **Location Lookup**: Identifies the country and region of the phone number.
- **Carrier Info**: Identifies the service provider.
- **Map Visualization**: Plots the location on an interactive map (opens in browser).

## Installation

1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```
2. Enter a phone number with the country code (e.g., `+14155552671`).
3. Click "Track Number".
4. View the details and click "Open Map in Browser" to see the location.

## Note
This tool provides location information based on the phone number's registration data (area code/country code). It **does not** provide real-time GPS tracking of the device.
