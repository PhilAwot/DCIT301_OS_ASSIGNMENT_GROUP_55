import time
import threading
from typing import Callable, List
from job import Job
from node import NodePool

class SupercomputerScheduler:
    """Parallel First-Fit scheduler for supercomputer simulation."""

    def __init__(self, node_pool: NodePool,
                 output_func: Callable[[str], None] = print,
                 stop_flag_func: Callable[[], bool] = lambda: False):
        self.node_pool = node_pool
        self.output = output_func
        self.stop_flag_func = stop_flag_func
        self.job_queue: List[Job] = []
        self.completed_jobs: List[Job] = []
        self.lock = threading.Lock()
        self.current_time = 0.0
        self.running_threads: List[threading.Thread] = []

    def submit_job(self, job: Job):
        job.arrival_time = self.current_time
        self.job_queue.append(job)
        self.output(f"[Time {self.current_time:.2f}s] Job {job.job_id} submitted "
                    f"({job.required_nodes} nodes, {job.execution_time}s)")

    def execute_job(self, job: Job):
        """Runs in a separate thread."""
        with self.lock:
            job.start_time = self.current_time
            self.output(f"[Time {self.current_time:.2f}s] Job {job.job_id} started "
                        f"({job.required_nodes} nodes)")

        # [FIX] Requirement: Minimize OS Noise
        # Removed the random noise calculation.
        time.sleep(job.execution_time)

        with self.lock:
            self.current_time += job.execution_time
            job.end_time = self.current_time
            self.node_pool.release_nodes(job)
            self.completed_jobs.append(job)

            self.output(f"[Time {self.current_time:.2f}s] Job {job.job_id} completed "
                        f"(turnaround: {job.get_turnaround_time():.2f}s)")
            self.output(self.node_pool.get_status())

    def run_simulation(self):
        self.output("\n=== STARTING PARALLEL FIRST-FIT SCHEDULING ===\n")

        while self.job_queue or self.running_threads:

            if self.stop_flag_func():
                self.output("\nSimulation stopped by user.\n")
                return

            # Try to start new jobs if resources allow
            with self.lock:
                # [FIX] Requirement: Scalable Job Scheduling
                # Instead of checking only job[0], we find the FIRST job that fits.
                job_to_run = None
                for job in self.job_queue:
                    if self.node_pool.can_allocate(job.required_nodes):
                        job_to_run = job
                        break
                
                if job_to_run:
                    self.job_queue.remove(job_to_run)
                    self.node_pool.allocate_nodes(job_to_run)

                    t = threading.Thread(target=self.execute_job, args=(job_to_run,))
                    t.start()
                    self.running_threads.append(t)

            # Remove finished threads
            self.running_threads = [t for t in self.running_threads if t.is_alive()]

            time.sleep(0.05)
            with self.lock:
                self.current_time += 0.05

        self.output("\n=== ALL JOBS COMPLETED ===\n")

    def calculate_metrics(self):
        if not self.completed_jobs:
            self.output("No jobs completed.")
            return

        self.output("\nPERFORMANCE METRICS")
        self.output("-" * 95)
        # Added Arrival, Burst, and Completion columns
        header = f"{'Job ID':<8} {'Nodes':<6} {'Arrival':<10} {'Burst':<10} {'Completion':<12} {'Turnaround':<12} {'Wait Time':<10}"
        self.output(header)
        self.output("-" * 95)

        total_turnaround = 0
        total_wait = 0

        for job in self.completed_jobs:
            # Metrics Mapping:
            # Arrival Time    = job.arrival_time
            # Burst Time      = job.execution_time
            # Completion Time = job.end_time
            # Turnaround Time = Completion - Arrival
            
            turnaround = job.end_time - job.arrival_time
            wait_time = turnaround - job.execution_time
            
            total_turnaround += turnaround
            total_wait += wait_time

            self.output(f"{job.job_id:<8} {job.required_nodes:<6} "
                        f"{job.arrival_time:<10.2f} {job.execution_time:<10.2f} "
                        f"{job.end_time:<12.2f} {turnaround:<12.2f} {wait_time:<10.2f}")

        avg_turn = total_turnaround / len(self.completed_jobs)
        avg_wait = total_wait / len(self.completed_jobs)

        self.output("-" * 95)
        self.output(f"Average Turnaround Time: {avg_turn:.2f}s")
        self.output(f"Average Waiting Time:    {avg_wait:.2f}s")