import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import threading
import time
import matplotlib.pyplot as plt

from scheduler import SupercomputerScheduler
from node import NodePool
from job import Job

class SchedulerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Supercomputer Scheduler Simulator")
        self.root.geometry("1100x750")
        
        # --- THEME CONFIGURATION (Matches gui2.py style) ---
        self.colors = {
            "bg_dark": "#0f172a",
            "bg_light": "#1e293b",
            "text": "#e2e8f0",
            "text_dim": "#94a3b8",
            "accent": "#3b82f6",     # Blue
            "accent_hover": "#2563eb",
            "success": "#10b981",    # Green
            "success_hover": "#059669",
            "danger": "#ef4444",     # Red
            "danger_hover": "#dc2626",
            "warning": "#f59e0b",    # Orange
            "warning_hover": "#d97706"
        }
        
        self.root.configure(bg=self.colors["bg_dark"])
        
        # Configure TTK Styles
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Frame & Label Styles
        self.style.configure("TFrame", background=self.colors["bg_dark"])
        self.style.configure("Card.TFrame", background=self.colors["bg_light"], relief="flat")
        self.style.configure("TLabel", background=self.colors["bg_light"], foreground=self.colors["text"], font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", background=self.colors["bg_dark"], foreground=self.colors["text"], font=("Segoe UI", 18, "bold"))
        self.style.configure("Dark.TLabel", background=self.colors["bg_dark"], foreground=self.colors["text"], font=("Segoe UI", 10))
        
        # Button Styles (Standard sizes, just colored)
        self.style.configure("TButton", font=("Segoe UI", 9, "bold"), borderwidth=0)
        
        # Blue Button (Generate)
        self.style.configure("Accent.TButton", background=self.colors["accent"], foreground="white")
        self.style.map("Accent.TButton", background=[("active", self.colors["accent_hover"])])
        
        # Green Button (Run)
        self.style.configure("Success.TButton", background=self.colors["success"], foreground="white")
        self.style.map("Success.TButton", background=[("active", self.colors["success_hover"])])
        
        # Red Button (Stop)
        self.style.configure("Danger.TButton", background=self.colors["danger"], foreground="white")
        self.style.map("Danger.TButton", background=[("active", self.colors["danger_hover"])])
        
        # Orange Button (Scalability)
        self.style.configure("Warning.TButton", background=self.colors["warning"], foreground="black")
        self.style.map("Warning.TButton", background=[("active", self.colors["warning_hover"])])

        self.job_rows = []
        self.stop_simulation = False
        self.simulation_thread = None

        self._create_widgets()

    def _create_widgets(self):
        # --- Header ---
        header_frame = ttk.Frame(self.root)
        header_frame.pack(pady=(15, 10), padx=20, fill=tk.X)
        ttk.Label(header_frame, text="Supercomputer Scheduler Simulator", style="Header.TLabel").pack(anchor="w")
        ttk.Label(header_frame, text="Group 55 • OS Project", style="Dark.TLabel", foreground=self.colors["text_dim"]).pack(anchor="w")

        # --- Top Control Panel (Inputs + Buttons) ---
        top_frame = ttk.Frame(self.root, style="Card.TFrame", padding=10)
        top_frame.pack(pady=5, padx=20, fill=tk.X)

        # Inputs
        ttk.Label(top_frame, text="Total Compute Nodes:").grid(row=0, column=0, padx=5, sticky="w")
        self.node_entry = ttk.Entry(top_frame, width=8)
        self.node_entry.insert(0, "8")
        self.node_entry.grid(row=0, column=1, padx=5)

        ttk.Label(top_frame, text="Number of Jobs:").grid(row=0, column=2, padx=5, sticky="w")
        self.num_jobs_entry = ttk.Entry(top_frame, width=8)
        self.num_jobs_entry.insert(0, "5")
        self.num_jobs_entry.grid(row=0, column=3, padx=5)

        # Buttons (Using styled TTK buttons)
        self.generate_button = ttk.Button(
            top_frame, text="Generate Jobs", command=self.generate_job_inputs, style="Accent.TButton"
        )
        self.generate_button.grid(row=0, column=4, padx=10)

        self.run_button = ttk.Button(
            top_frame, text="Run Simulation", command=self.start_simulation_thread, style="Success.TButton"
        )
        self.run_button.grid(row=0, column=5, padx=10)

        self.stop_button = ttk.Button(
            top_frame, text="Stop Simulation", command=self.stop_simulation_func, style="Danger.TButton"
        )
        self.stop_button.grid(row=0, column=6, padx=10)

        self.scalability_button = ttk.Button(
            top_frame, text="Run Scalability Test", command=self.start_scalability_thread, style="Warning.TButton"
        )
        self.scalability_button.grid(row=0, column=7, padx=10)

        # --- Job Inputs Container ---
        jobs_container_frame = ttk.LabelFrame(self.root, text=" Job Definitions ", style="Card.TFrame", padding=10)
        # Custom styling for LabelFrame text color needed usually, but standard theme helps.
        # We manually color the label text if needed, but basic theme usually handles it.
        jobs_container_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=False)

        # Canvas for scrolling
        canvas_frame = tk.Frame(jobs_container_frame, bg=self.colors["bg_light"])
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(canvas_frame, height=200, bg=self.colors["bg_light"], highlightthickness=0)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollbar.pack(side=tk.RIGHT, fill="y")

        self.jobs_frame = ttk.Frame(canvas, style="Card.TFrame")
        self.jobs_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.jobs_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # --- Output Console ---
        output_container = ttk.Frame(self.root, style="TFrame")
        output_container.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)
        
        ttk.Label(output_container, text="Simulation Output:", style="Dark.TLabel").pack(anchor="w", pady=(0,5))

        self.output_text = scrolledtext.ScrolledText(
            output_container, wrap=tk.WORD, font=("Consolas", 10), state=tk.DISABLED,
            bg="#0c141f", fg=self.colors["text"], insertbackground="white", 
            relief="flat", highlightthickness=1, highlightbackground=self.colors["bg_light"]
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)

    def generate_job_inputs(self):
        for widget in self.jobs_frame.winfo_children():
            widget.destroy()
        self.job_rows.clear()

        try:
            num_jobs = int(self.num_jobs_entry.get())
            if num_jobs <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Enter a valid positive number of jobs")
            return

        # Header Row
        ttk.Label(self.jobs_frame, text="Job ID", width=10, font=("Segoe UI", 9, "bold")).grid(row=0, column=0, pady=5)
        ttk.Label(self.jobs_frame, text="Nodes Required", width=15, font=("Segoe UI", 9, "bold")).grid(row=0, column=1, pady=5)
        ttk.Label(self.jobs_frame, text="Execution Time (s)", width=15, font=("Segoe UI", 9, "bold")).grid(row=0, column=2, pady=5)

        for i in range(num_jobs):
            ttk.Label(self.jobs_frame, text=f"Job {i+1}", width=10).grid(row=i+1, column=0, padx=5, pady=2)
            nodes_entry = ttk.Entry(self.jobs_frame, width=15)
            nodes_entry.insert(0, "1")
            nodes_entry.grid(row=i+1, column=1, padx=5, pady=2)
            exec_entry = ttk.Entry(self.jobs_frame, width=15)
            exec_entry.insert(0, "2")
            exec_entry.grid(row=i+1, column=2, padx=5, pady=2)
            self.job_rows.append((nodes_entry, exec_entry))

    def output(self, message: str):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.root.update()

    def stop_simulation_func(self):
        self.stop_simulation = True
        self.output("Stop requested...")

    def start_simulation_thread(self):
        self.simulation_thread = threading.Thread(target=self.run_simulation)
        self.stop_simulation = False
        self.simulation_thread.start()

    def start_scalability_thread(self):
        self.simulation_thread = threading.Thread(target=self.run_scalability_test)
        self.stop_simulation = False
        self.simulation_thread.start()

    def run_simulation(self):
        try:
            total_nodes = int(self.node_entry.get())
            if total_nodes <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Enter a valid positive number of compute nodes")
            return

        jobs_to_submit = []
        for idx, (nodes_entry, exec_entry) in enumerate(self.job_rows, start=1):
            try:
                nodes_required = int(nodes_entry.get())
                exec_time = float(exec_entry.get())
                if nodes_required <= 0 or exec_time <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Input Error", f"Invalid values for Job {idx}")
                return
            jobs_to_submit.append((idx, nodes_required, exec_time))

        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.run_button.config(state=tk.DISABLED, text="Running...")

        node_pool = NodePool(total_nodes)
        scheduler = SupercomputerScheduler(node_pool, output_func=self.output)

        for job_id, nodes_required, exec_time in jobs_to_submit:
            if self.stop_simulation:
                self.output("Simulation stopped by user.")
                break
            job = Job(job_id, nodes_required, exec_time)
            scheduler.submit_job(job)
            time.sleep(0.3)

        if not self.stop_simulation:
            scheduler.run_simulation()
            scheduler.calculate_metrics()

        self.run_button.config(state=tk.NORMAL, text="Run Simulation")
        self.stop_simulation = False

    def run_scalability_test(self):
        """
        [CRITICAL REQUIREMENT: Demonstrate Scalability]
        Automates the benchmarking of the OS across increasing node counts.
        """
        try:
            base_jobs = []
            for idx, (nodes_entry, exec_entry) in enumerate(self.job_rows, start=1):
                nodes_required = int(nodes_entry.get())
                exec_time = float(exec_entry.get())
                base_jobs.append((idx, nodes_required, exec_time))
        except ValueError:
            messagebox.showerror("Input Error", "Invalid job inputs")
            return

        self.scalability_button.config(state=tk.DISABLED, text="Testing...")
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)

        # Scalability Node Counts
        node_counts = [2, 3, 4, 5,]
        execution_times = []

        for nodes in node_counts:
            if self.stop_simulation:
                self.output("Scalability test stopped by user.")
                break
            self.output(f"\n=== Running simulation with {nodes} nodes ===")
            start_time = time.time()
            node_pool = NodePool(nodes)
            scheduler = SupercomputerScheduler(node_pool, output_func=self.output)
            for job_id, nodes_req, exec_time in base_jobs:
                if self.stop_simulation:
                    break
                job = Job(job_id, nodes_req, exec_time)
                scheduler.submit_job(job)
                time.sleep(0.1)
            if self.stop_simulation:
                break
            scheduler.run_simulation()
            end_time = time.time()
            total_time = end_time - start_time
            execution_times.append(total_time)
            self.output(f"Total execution time for {nodes} nodes: {total_time:.2f}s\n")

        if not self.stop_simulation and execution_times:
            # Use Dark Background for Plot to match theme
            plt.style.use('dark_background')
            plt.figure(figsize=(8,5))
            plt.plot(node_counts[:len(execution_times)], execution_times, marker='o', linestyle='-', color='#3b82f6', linewidth=2)
            plt.title("Scalability Test - Execution Time vs Number of Nodes", color="white")
            plt.xlabel("Number of Nodes", color="white")
            plt.ylabel("Total Execution Time (s)", color="white")
            plt.grid(True, color="#334155")
            plt.show()

        self.scalability_button.config(state=tk.NORMAL, text="Run Scalability Test")
        self.stop_simulation = False

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    gui = SchedulerGUI()
    gui.run()