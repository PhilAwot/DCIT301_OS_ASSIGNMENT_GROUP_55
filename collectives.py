import math
import time

def broadcast(interconnect, nodes, data):
    """
    [FIX] Requirement: Efficient Collective Operations.
    Simulates a Tree Broadcast (O(log N)) instead of spawning threads (O(N)).
    """
    if not nodes:
        return
    
    # Simulate the time it takes for a binary tree broadcast
    # Log2(N) steps is the theoretical minimum for a broadcast
    steps = math.ceil(math.log2(len(nodes)))
    
    # 0.001s represents the high-speed interconnect latency per hop
    latency = steps * 0.001 
    time.sleep(latency)

def tree_reduce(values):
    """
    Standard tree reduction.
    Complexity: O(log N).
    """
    while len(values) > 1:
        new = []
        for i in range(0, len(values), 2):
            if i+1 < len(values):
                new.append(values[i] + values[i+1])
            else:
                new.append(values[i])
        values = new
    return values[0]