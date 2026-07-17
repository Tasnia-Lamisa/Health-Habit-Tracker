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