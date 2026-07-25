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
                    habit_obj = Habit(
                        items["date"], items["sleep"],items["water"], items["exercise"]
                    )
                    self.habits.append(habit_obj)
                    self.dates_set.add(items["date"])
        except (json.JSONDecodeError, KeyError):
            messagebox.showwarning(
                "Corrupted File", "Data file was unreadable. Starting clean."
            )

class HabitTrackerGUI:
    def __init__(self,root):
        self.root = root
        self.root.title("Health Habit Tracker")
        self.root.geometry("720x560")
        self.root.resizable(False, False)

        self.manager = Manager()

        self.FIELD_LABELS = (
            "Date     (YYYY-MM-DD):",
            "Sleep    (Hours):",
            "Water    (Liters):",
            "Exercise (Minutes):",
        )

        self.create_widget()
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

        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=2,column=0,columnspan=4, pady=10)
        self.btn_add= ttk.Button(btn_frame,text="Add Record", command=self.handle_add)
        self.btn_add.pack(side="left",padx=5)
        self.btn_delete=ttk.Button(btn_frame,text="Delete Selected",command=self.handle_delete)
        self.btn_delete.pack(side="left",padx=5)
        self.btn_clear=ttk.Button(btn_frame,text="Clear Fields",command=self.clear_entries)
        self.btn_clear.pack(side="left",padx=5)
        self.btn_stats=ttk.Button(btn_frame,text="View Stats",command=self.handle_stats)
        self.btn_stats.pack(side="left",padx=5)

        table_frame=ttk.LabelFrame(self.root, text="History Log",padding=5)
        table_frame.pack(fill="both",expand=True,padx=15,pady=5)
        columns=("date","sleep","water","exercise")
        self.tree= ttk.Treeview(table_frame,columns=columns,show="headings")
        self.tree.heading("date",text="Date")
        self.tree.heading("sleep",text="Sleep(hrs)")
        self.tree.heading("water",text="Water(L)")
        self.tree.heading("exercise",text="Exercise(mins)")
        self.tree.column("date",width=120,anchor="center")
        self.tree.column("sleep",width=100,anchor="center")
        self.tree.column("water",width=100,anchor="center")
        self.tree.column("exercise",width=130,anchor="center")
        self.tree.pack(fill="both",expand=True)

        self.stats_frame =ttk.LabelFrame(self.root,text="NumPy statistics Dashboard",padding=10)
        self.stats_frame.pack(fill="x",padx=15,pady=10)
        self.lbl_dashboard=ttk.Label(self.stats_frame,text="No stats yet. Click'View Stats'.",font=("Arial",10,"italic"),justify="left",)
        self.lbl_dashboard.pack(anchor="w")

    def handle_add(self):
        """Collects feild data, validates it, sends it to the manager"""
        date_str=self.entry_date.get().strip()
        try:
            try:
                datetime.strptime(date_str,"%Y-%m-%d")
            except ValueError:
                raise ValueError("Date must be in YYYY-MM-DD format.")
            sleep_val=float(self.entry_sleep.get())
            water_val=float(self.entry_water.get())
            exercise_val= int(self.entry_exercise.get())
            if not(0<= sleep_val <=24):
                raise ValueError("sleep hours must in between 0 and 24")
            if water_val < 0:
                raise ValueError("water intake cant be negative")
            if not(0<exercise_val <1440):
                raise ValueError("Please input correct duration of exercise")
            


            self.manager.add_record(date_str,sleep_val,water_val,exercise_val)
            self.refresh_table()
            self.clear_entries()
            messagebox.showinfo("success",f"Record added for{date_str}!")
        except ValueError as err:
            messagebox.showerror("iNvalid Input", str(err))
    def handle_delete(self):
        """Deletes the selected row from the table and backend"""
        selected_item=self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selection Required","Please select a row to delete first.")
            return
        values= self.tree.item(selected_item,"values")
        target_date=values[0]
        if messagebox.askyesno("Confirm",f"Delete record for{target_date}?"):

            try:
                self.manager.delete_record(target_date)
                self.refresh_table()
                messagebox.showinfo("Deleted", "record removed.")
            except KeyError as err:
                messagebox.showerror("Error",str(err))    

                               
    def handle_stats(self):
        """Computes and displays NumPY powered statistics."""
        metrics=self.manager.calculate_numpy_stats()
        if not metrics:

            self.lbl_dashboard.config(text="No records yet. Add a log entry first.",font=("Arial",10,"italic"))  
            return
        summary_text=(
            f"Avg Sleep:{metrics['avg_sleep']:.2f} hrs | "
            f"Max Sleep:{metrics['max_sleep']:.1f} hrs | "
            f"Sleep std dev:{metrics['std_sleep']:.2f}\n"
            f"Avg water:{metrics['avg_water']:.2f} L | "
            f"Max water:{metrics['max_water']:.1f} L \n"
            f"Avg exercise:{metrics['avg_exercise']:.1f}  mins | "
            f"Median exercise:{metrics['median_exercise']:.1f} mins |"
            f"Total exercise:{metrics['total_exercise']:.0f} mins "    
        )
        self.lbl_dashboard.config(text=summary_text, font=("Courier",9,"bold"))   
    def refresh_table(self):
        """Clears and repopulates the Treeview from the manager's data """
        for row in self.tree.get_children():
            self.tree.delete(row)
        for h in self.manager.habits:
                self.tree.insert("","end", values=(h.date,h.sleep,h.water,h.exercise))

    def clear_entries(self):
        """Clears all input fields"""
        self.entry_date.delete(0, tk.END)
        self.entry_sleep.delete(0,tk.END)
        self.entry_water.delete(0, tk.END)
        self.entry_exercise.delete(0,tk.END)

if  __name__=="__main__":
    root_window = tk.Tk()
    app= HabitTrackerGUI(root_window)
    root_window.mainloop()






