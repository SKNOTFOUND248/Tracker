import customtkinter as ctk
import phonenumbers
from phonenumbers import geocoder, carrier
from geopy.geocoders import Nominatim
import tkintermapview
import threading
import time
import random

# Configuration
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class PhoneTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("Real-Time Phone Tracker (Simulation)")
        self.geometry("1000x700")
        
        # Grid layout
        self.grid_columnconfigure(0, weight=0) # Sidebar
        self.grid_columnconfigure(1, weight=1) # Map Area
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar_frame = ctk.CTkFrame(self, width=300, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Tracker Pro", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Input
        self.phone_entry = ctk.CTkEntry(self.sidebar_frame, placeholder_text="Enter Number (+1...)", width=250)
        self.phone_entry.grid(row=1, column=0, padx=20, pady=10)

        self.track_button = ctk.CTkButton(self.sidebar_frame, text="Locate Number", command=self.locate_number)
        self.track_button.grid(row=2, column=0, padx=20, pady=10)

        # Info Display
        self.info_frame = ctk.CTkFrame(self.sidebar_frame)
        self.info_frame.grid(row=3, column=0, padx=20, pady=20, sticky="ew")
        
        self.country_label = ctk.CTkLabel(self.info_frame, text="Country: -", anchor="w")
        self.country_label.grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        
        self.carrier_label = ctk.CTkLabel(self.info_frame, text="Carrier: -", anchor="w")
        self.carrier_label.grid(row=1, column=0, padx=10, pady=5, sticky="ew")

        self.coords_label = ctk.CTkLabel(self.info_frame, text="Lat/Lng: -", anchor="w")
        self.coords_label.grid(row=2, column=0, padx=10, pady=5, sticky="ew")

        # Live Tracking Controls
        self.live_label = ctk.CTkLabel(self.sidebar_frame, text="Live Tracking Mode", font=ctk.CTkFont(size=16, weight="bold"))
        self.live_label.grid(row=4, column=0, padx=20, pady=(30, 10))

        self.start_live_btn = ctk.CTkButton(self.sidebar_frame, text="Start Simulation", fg_color="green", command=self.toggle_simulation, state="disabled")
        self.start_live_btn.grid(row=5, column=0, padx=20, pady=10)
        
        self.status_label = ctk.CTkLabel(self.sidebar_frame, text="Status: Idle", text_color="gray")
        self.status_label.grid(row=6, column=0, padx=20, pady=10)

        # --- Map Area ---
        self.map_widget = tkintermapview.TkinterMapView(self, corner_radius=0)
        self.map_widget.grid(row=0, column=1, sticky="nsew")
        
        # Set default map position (e.g., New York)
        self.map_widget.set_position(40.7128, -74.0060)
        self.map_widget.set_zoom(10)

        # Variables
        self.current_marker = None
        self.is_simulating = False
        self.current_lat = 0
        self.current_lng = 0
        self.simulation_thread = None

    def locate_number(self):
        number = self.phone_entry.get()
        self.status_label.configure(text="Processing...", text_color="orange")
        
        try:
            parsed_number = phonenumbers.parse(number)
            if not phonenumbers.is_valid_number(parsed_number):
                self.status_label.configure(text="Invalid Number", text_color="red")
                return

            # Basic Info
            location_desc = geocoder.description_for_number(parsed_number, "en")
            carrier_name = carrier.name_for_number(parsed_number, "en")
            
            self.country_label.configure(text=f"Country: {location_desc}")
            self.carrier_label.configure(text=f"Carrier: {carrier_name}")

            # Geocoding
            geolocator = Nominatim(user_agent="phone_tracker_app_demo")
            location = geolocator.geocode(location_desc)
            
            if location:
                self.current_lat = location.latitude
                self.current_lng = location.longitude
                
                self.coords_label.configure(text=f"Lat: {self.current_lat:.4f}\nLng: {self.current_lng:.4f}")
                
                # Update Map
                self.map_widget.set_position(self.current_lat, self.current_lng)
                self.map_widget.set_zoom(10)
                
                if self.current_marker:
                    self.map_widget.delete_marker(self.current_marker)
                
                self.current_marker = self.map_widget.set_marker(self.current_lat, self.current_lng, text="Target Location")
                
                self.status_label.configure(text="Location Found", text_color="green")
                self.start_live_btn.configure(state="normal")
            else:
                self.status_label.configure(text="Could not geocode", text_color="red")

        except Exception as e:
            self.status_label.configure(text=f"Error: {str(e)}", text_color="red")

    def toggle_simulation(self):
        if not self.is_simulating:
            self.is_simulating = True
            self.start_live_btn.configure(text="Stop Simulation", fg_color="red")
            self.status_label.configure(text="Live Tracking Active", text_color="#00ff00")
            
            # Start thread
            self.simulation_thread = threading.Thread(target=self.run_simulation)
            self.simulation_thread.daemon = True
            self.simulation_thread.start()
        else:
            self.is_simulating = False
            self.start_live_btn.configure(text="Start Simulation", fg_color="green")
            self.status_label.configure(text="Simulation Stopped", text_color="gray")

    def run_simulation(self):
        # Simulate movement around the initial point
        lat = self.current_lat
        lng = self.current_lng
        
        step_size = 0.001 # approx 100m
        
        while self.is_simulating:
            # Random walk
            lat += random.uniform(-step_size, step_size)
            lng += random.uniform(-step_size, step_size)
            
            # Update UI from thread safely
            self.map_widget.set_position(lat, lng)
            if self.current_marker:
                self.current_marker.set_position(lat, lng)
            
            # Update text
            self.coords_label.configure(text=f"Lat: {lat:.5f}\nLng: {lng:.5f}")
            
            time.sleep(1) # Update every second

if __name__ == "__main__":
    app = PhoneTrackerApp()
    app.mainloop()
