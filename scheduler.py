"""CPU scheduling algorithms for the Process Scheduling Simulator.

All times are non-negative integer units. A lower priority number means
higher priority. Context-switch overhead is assumed to be zero.
"""
from dataclasses import dataclass, asdict
from collections import deque
from typing import List, Dict


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 1


@dataclass(frozen=True)
class Slice:
    pid: str
    start: int
    end: int


ALGORITHMS = (
    "First Come First Served (FCFS)",
    "Shortest Job First (SJF)",
    "Shortest Remaining Time First (SRTF)",
    "Priority (Non-preemptive)",
    "Priority (Preemptive)",
    "Round Robin (RR)",
)


def validate_processes(processes: List[Process]) -> None:
    if not processes:
        raise ValueError("Add at least one process.")
    if len(processes) > 30:
        raise ValueError("Maximum 30 processes supported.")
    seen = set()
    total_burst = 0
    for p in processes:
        if not isinstance(p.pid, str) or not p.pid.strip():
            raise ValueError("Each process needs a non-empty Process ID.")
        if p.pid == "IDLE":
            raise ValueError("IDLE is reserved. Choose another Process ID.")
        if p.pid in seen:
            raise ValueError(f"Duplicate process ID: {p.pid}")
        seen.add(p.pid)
        for label, val in (("arrival", p.arrival), ("burst", p.burst), ("priority", p.priority)):
            if type(val) is not int:
                raise ValueError(f"{p.pid}: {label} must be a whole number.")
        if p.arrival < 0 or p.arrival > 1000:
            raise ValueError(f"{p.pid}: arrival must be between 0 and 1000.")
        if p.burst < 1 or p.burst > 1000:
            raise ValueError(f"{p.pid}: burst must be between 1 and 1000.")
        if p.priority < 1 or p.priority > 100:
            raise ValueError(f"{p.pid}: priority must be between 1 and 100.")
        total_burst += p.burst
    if total_burst > 10000:
        raise ValueError("Total burst time must not exceed 10,000 time units.")


def _append(timeline: List[Slice], pid: str, start: int, end: int) -> None:
    if end <= start:
        return
    if timeline and timeline[-1].pid == pid and timeline[-1].end == start:
        last = timeline[-1]
        timeline[-1] = Slice(pid, last.start, end)
    else:
        timeline.append(Slice(pid, start, end))


def _nonpreemptive(processes: List[Process], kind: str) -> List[Slice]:
    todo = {p.pid: p for p in processes}
    order = {p.pid: i for i, p in enumerate(processes)}
    t = 0
    timeline = []
    while todo:
        ready = [p for p in todo.values() if p.arrival <= t]
        if not ready:
            next_t = min(p.arrival for p in todo.values())
            _append(timeline, "IDLE", t, next_t)
            t = next_t
            continue
        if kind == "fcfs":
            selected = min(ready, key=lambda p: (p.arrival, order[p.pid]))
        elif kind == "sjf":
            selected = min(ready, key=lambda p: (p.burst, p.arrival, order[p.pid]))
        else:
            selected = min(ready, key=lambda p: (p.priority, p.arrival, order[p.pid]))
        _append(timeline, selected.pid, t, t + selected.burst)
        t += selected.burst
        del todo[selected.pid]
    return timeline


def _preemptive(processes: List[Process], kind: str) -> List[Slice]:
    remaining = {p.pid: p.burst for p in processes}
    order = {p.pid: i for i, p in enumerate(processes)}
    t = 0
    timeline = []
    while any(x > 0 for x in remaining.values()):
        ready = [p for p in processes if p.arrival <= t and remaining[p.pid] > 0]
        if not ready:
            next_t = min(p.arrival for p in processes if remaining[p.pid] > 0)
            _append(timeline, "IDLE", t, next_t)
            t = next_t
            continue
        if kind == "srtf":
            selected = min(ready, key=lambda p: (remaining[p.pid], p.arrival, order[p.pid]))
        else:
            selected = min(ready, key=lambda p: (p.priority, p.arrival, order[p.pid]))
        _append(timeline, selected.pid, t, t + 1)
        remaining[selected.pid] -= 1
        t += 1
    return timeline


def _round_robin(processes: List[Process], quantum: int) -> List[Slice]:
    if type(quantum) is not int or quantum <= 0 or quantum > 1000:
        raise ValueError("Time quantum must be an integer between 1 and 1000.")
    ordered = sorted(enumerate(processes), key=lambda item: (item[1].arrival, item[0]))
    remaining = {p.pid: p.burst for p in processes}
    i = 0
    q = deque()
    t = 0
    timeline = []
    while i < len(ordered) or q:
        if not q:
            next_arrival = ordered[i][1].arrival
            _append(timeline, "IDLE", t, next_arrival)
            t = max(t, next_arrival)
            while i < len(ordered) and ordered[i][1].arrival <= t:
                q.append(ordered[i][1].pid)
                i += 1
        pid = q.popleft()
        duration = min(quantum, remaining[pid])
        _append(timeline, pid, t, t + duration)
        t += duration
        remaining[pid] -= duration
        # New arrivals during the slice enter the queue before the old process.
        while i < len(ordered) and ordered[i][1].arrival <= t:
            q.append(ordered[i][1].pid)
            i += 1
        if remaining[pid]:
            q.append(pid)
    return timeline


def simulate(processes: List[Process], algorithm: str, quantum: int = 2) -> Dict:
    """Return timeline, per-process metrics, and aggregate statistics."""
    validate_processes(processes)
    if algorithm not in ALGORITHMS:
        raise ValueError("Unknown scheduling algorithm.")
    if algorithm == ALGORITHMS[0]:
        timeline = _nonpreemptive(processes, "fcfs")
    elif algorithm == ALGORITHMS[1]:
        timeline = _nonpreemptive(processes, "sjf")
    elif algorithm == ALGORITHMS[2]:
        timeline = _preemptive(processes, "srtf")
    elif algorithm == ALGORITHMS[3]:
        timeline = _nonpreemptive(processes, "priority")
    elif algorithm == ALGORITHMS[4]:
        timeline = _preemptive(processes, "priority")
    else:
        timeline = _round_robin(processes, quantum)
    first = {}
    completion = {}
    for segment in timeline:
        if segment.pid != "IDLE":
            first.setdefault(segment.pid, segment.start)
            completion[segment.pid] = segment.end
    rows = []
    for p in processes:
        turnaround = completion[p.pid] - p.arrival
        waiting = turnaround - p.burst
        response = first[p.pid] - p.arrival
        rows.append({
            "Process": p.pid,
            "Arrival": p.arrival,
            "Burst": p.burst,
            "Priority": p.priority,
            "Completion": completion[p.pid],
            "Turnaround": turnaround,
            "Waiting": waiting,
            "Response": response,
        })
    n = len(processes)
    total_burst = sum(p.burst for p in processes)
    makespan = max(segment.end for segment in timeline)
    stats = {
        "Average Waiting": sum(r["Waiting"] for r in rows) / n,
        "Average Turnaround": sum(r["Turnaround"] for r in rows) / n,
        "Average Response": sum(r["Response"] for r in rows) / n,
        "CPU Utilization": 100.0 * total_burst / makespan,
        "Throughput": n / makespan,
        "Total Time": makespan,
        "Context Switches": sum(
            1 for a, b in zip(timeline, timeline[1:])
            if a.pid != "IDLE" and b.pid != "IDLE" and a.pid != b.pid
        ),
    }
    return {"algorithm": algorithm, "timeline": [asdict(x) for x in timeline], "rows": rows, "stats": stats}


def compare_all(processes: List[Process], quantum: int = 2) -> List[Dict]:
    return [simulate(processes, algorithm, quantum) for algorithm in ALGORITHMS]


SAMPLE_PROCESSES = [
    Process("P1", 0, 7, 3),
    Process("P2", 2, 4, 1),
    Process("P3", 4, 1, 2),
    Process("P4", 5, 4, 2),
    Process("P5", 6, 6, 4),
]
