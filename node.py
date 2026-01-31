import time
import random

class Node:
    """Represents a single compute node."""

    def __init__(self, node_id: int):
        self.node_id = node_id

class NodePool:
    """Manages all compute nodes in the system."""

    def __init__(self, total_nodes: int):
        self.total_nodes = total_nodes
        self.available_nodes = total_nodes
        self.allocated_nodes = {}  # job_id -> allocated nodes

    def can_allocate(self, required_nodes: int) -> bool:
        return self.available_nodes >= required_nodes

    def allocate_nodes(self, job) -> bool:
        if self.can_allocate(job.required_nodes):
            self.available_nodes -= job.required_nodes
            self.allocated_nodes[job.job_id] = job.required_nodes
            return True
        return False

    def release_nodes(self, job):
        if job.job_id in self.allocated_nodes:
            self.available_nodes += self.allocated_nodes[job.job_id]
            del self.allocated_nodes[job.job_id]

    def get_status(self) -> str:
        return f"Nodes: {self.available_nodes}/{self.total_nodes} available"