from typing import Optional

class Job:
    """Represents a computational job."""

    def __init__(self, job_id: int, required_nodes: int, execution_time: float):
        self.job_id = job_id
        self.required_nodes = required_nodes
        self.execution_time = execution_time
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.arrival_time: Optional[float] = 0

    def get_waiting_time(self) -> float:
        return max(0, (self.start_time - self.arrival_time) if self.start_time else 0)

    def get_turnaround_time(self) -> float:
        return max(0, (self.end_time - self.arrival_time) if self.end_time else 0)