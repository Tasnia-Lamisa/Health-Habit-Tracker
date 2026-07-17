import os
import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import numpy as np

class Habit:
    """Represents a single day's habit record"""
    def __init__(self, date, sleep, water, exercise):
        self.date = date
        self.sleep = sleep
        self.water = water
        self.exercise = exercise
    def to_dict(self):
        """Converts object data to a dictionary for JSON Serialization"""
        return {
            "date": self.date,
            "sleep": self.sleep,
            "water": self.water,
            "exercise": self.exercise,
        }
    
class Manager:
    """ Controls the collection of record , file storage and stats"""
    def __init__(self, filename="habit_data.json"):
        self.filename = filename
        self.habits = []
        self.dates_set = set()
        self.load_from_file()
    def add_record(self, date, sleep, water, exercise):
        """Validates duplicates and adds new records"""
        if date in self.dates_set:
            raise ValueError(f"A record for the date '{date}' already exists.")
        new_habit = Habit(date, sleep, water, exercise)
        self.habits.append(new_habit)
        self.dates_set.add(date)
        self.save_to_file()
    def delete_record(self,date):
        """Removes a record by it unique date key"""
        if date not in self.dates_set:
            raise KeyError(f"No record found for date '{date}'.")

        self.habits = [h for h in self.habits if h.date != date ]
        self.dates_set.remove(date)
        self.save_to_file()
    def search_record(self, date):
        """Finds and returs a specific day's log, or None."""
        for h in self.habits:
            if h.date == date:
                return h
        return None
    def calculate_numpy_stats(self):
        """Uses Numpy to compute statistical summaries from records"""
        if not self.habits:
            return None
        sleep_array = np.array([h.sleep for h in self.habits], dtype=float)
        water_array = np.array([h.water for h in self.habits], dtype=float)
        exercise_array = np.array([h.exercise for h in self.habits], dtype=float)
        
        return{
            "avg_sleep": np.mean(sleep_array),
            "max_sleep": np.max(sleep_array),
            "std_sleep": np.std(sleep_array),
            "avg_water": np.mean(water_array),
            "max_water": np.max(water_array),
            "avg_exercise": np.mean(exercise_array),
            "median_exercise": np.median(exercise_array),
            "total_exercise": np.sum(exercise_array),
        }
    def save_to_file(self):
        """Saves current in-memory records out to a json file"""
        try:
            data_to_save = [h.to_dict() for h in self.habits]
            with open(self.filename, "w") as f:
                json.dump(data_to_save, f, indent=4)
        except IOError:
            messagebox.showerror("File Error", "Failed to write data to disk.")

    def load_from_file(self):
        """Loads data from file and safely handles missing files"""
        if not os.path.exists(self.filename):
            return
        try:
            with open(self.filename, "r") as f:
                raw_data = json.load(f)
                for items in raw_data:
                    habit_obj = habit(
                        item["date"], item["sleep"], item["exercise"]
                    )
                    self.habits.append(habit_obj)
                    self.dates_set.add(item["date"])
        except (json.JSONDecodeError, KeyError):
            messagebox.showwarning(
                "Corrupted File", "Data file was unreadable. Starting clean."
            )

class HabitTrackerGUI:
    def __init__(self,root):
        self.root = root
        self.root.title("Health Habit Tracker")
        self.root.geometry("720x560")
        self.root.resizeable(False, False)

        self.manager = Manager()

        self.FIELD_LABELS = (
            "Date     (YYYY-MM-DD):",
            "Sleep    (Hours):",
            "Water    (Liters):",
            "Exercise (Minutes):",
        )

        self.create_widgets()
        self.refresh_table()
    def create_widget(self):
        input_frame = ttk.LabelFrame(self.root, text="Log Daily Metrics" , padding=10)
        input_frame.pack(fill="x" , padx=15, pady=10)

        ttk.Label(input_frame, text=self.FIELD_LABELS[0]).grid(row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.entry_date = ttk.Entry(input_frame)
        self.entry_date.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text=self.FIELD_LABELS[1]).grid(row=0, column=2, sticky="w", padx=5, pady=5
        )
        self.entry_sleep = ttk.Entry(input_frame)
        self.entry_sleep.grid(row=0, column=3, padx=5, pady=5)
       
        ttk.Label(input_frame, text=self.FIELD_LABELS[2]).grid(row=1, column=0, sticky="w", padx=5, pady=5
        )
        self.entry_water = ttk.Entry(input_frame)
        self.entry_water.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text=self.FIELD_LABELS[3]).grid(row=1, column=2, sticky="w", padx=5, pady=5
        )
        self.entry_exercise = ttk.Entry(input_frame)
        self.entry_exercise.grid(row=1, column=3, padx=5, pady=5)