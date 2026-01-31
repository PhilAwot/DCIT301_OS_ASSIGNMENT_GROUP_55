import time
import random
from queue import Queue

class Interconnect:
    """Simulates high-speed interconnect using message queues."""

    def __init__(self):
        self.queues = {}

    def register_node(self, node_id: int):
        self.queues[node_id] = Queue()

    def send(self, src, dest, data):
        latency = random.uniform(0.001, 0.01)  # fast network
        time.sleep(latency)
        self.queues[dest].put((src, data))

    def receive(self, node_id):
        if not self.queues[node_id].empty():
            return self.queues[node_id].get()
        return None
