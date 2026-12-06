# CPU Scheduling Lab — Operating Systems Project #5

A complete, beginner-friendly **Process Scheduling Simulation** desktop-browser app built with **Python + Streamlit + Plotly**. It runs locally in your browser; no account, paid API, or database is needed.

## Features
- Six algorithms: FCFS, SJF, SRTF, Priority (non-preemptive), Priority (preemptive), Round Robin
- Editable table for process IDs, arrival times, burst times, and priorities
- Round Robin time quantum control
- Gantt chart including CPU idle intervals
- Completion, waiting, turnaround and response time for each process
- CPU utilization, throughput, context-switch count, total execution time
- Comparison of all algorithms with selectable chart metrics
- CSV downloads, documentation tab, and unit tests

## Requirements
- Python 3.10 or newer (Python 3.13 is supported by current versions of these packages)
- Windows, macOS, or Linux

## Run on Windows (PowerShell / VS Code terminal)

Open this folder in VS Code, then:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, skip the activation command and run instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

In a browser, open **http://localhost:8501** (Streamlit usually opens it automatically).

## Run on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run the automated tests

```bash
python -m unittest discover -s tests -v
```

## How to use
1. Open **Process Setup** and add your processes in the editable table.
2. Select a scheduling algorithm in the left sidebar.
3. Set a time quantum if using Round Robin.
4. Open **Simulation** to see the Gantt chart and per-process metrics.
5. Open **Algorithm Comparison** to compare all six policies or download results.
6. Open **Learn & Guide** for definitions.

## Formulas

- Completion time (CT): time at which a process finishes
- Turnaround time (TAT) = CT - arrival time (AT)
- Waiting time (WT) = TAT - burst time (BT)
- Response time (RT) = first CPU start - AT
- CPU utilization (%) = busy CPU time / makespan × 100
- Throughput = completed processes / makespan

## Algorithms

| Algorithm | Preemptive? | Selection rule |
|---|---|---|
| FCFS | No | Earliest arrival |
| SJF | No | Smallest total burst among ready processes |
| SRTF | Yes | Smallest remaining burst among ready processes |
| Priority NP | No | Lowest priority number among ready processes |
| Priority P | Yes | Lowest priority number among ready processes |
| RR | Yes (by quantum) | FIFO ready queue, each process gets up to a time quantum |

## Assumptions & limitations

- A **single CPU** and integer time units.
- Burst time is positive; all processes are CPU-bound with no I/O.
- Zero context-switch overhead; idle intervals appear in the chart.
- Fixed priority: **1 is the highest priority**. No aging. Starvation is possible with SJF / Priority.
- At exact ties, break by arrival time, then the original row order.
- Round Robin arrivals at the end of a quantum enter the queue before the just-executed process is requeued.
- Input limits: 30 processes, arrival times 0–1000, burst 1–1000, priorities 1–100, total burst <= 10,000.
- Adjacent slices for the same process merge on the Gantt chart. A context switch counts only changes between different *running processes*; transitions involving IDLE are not counted.
- Example metrics are educational and do not measure real OS performance.

## Suggested 3-minute presentation
1. **Problem (30s):** CPU must choose which ready process runs.
2. **Algorithms (45s):** Different selection rules improve different metrics.
3. **Live demo (60s):** Edit arrival/burst, select SRTF, show a preemption in Gantt chart; change to RR and adjust quantum.
4. **Comparison (30s):** Show which policy minimizes waiting time on the example dataset.
5. **Tradeoffs (15s):** Fairness vs average waiting time; priority scheduling can cause starvation.

## File layout

```text
app.py                  Streamlit UI and plots
scheduler.py            Core algorithms, validation and metrics
requirements.txt        Python dependencies
tests/test_scheduler.py Unit tests
README.md               Installation, formulas, explanation
run_windows.bat         Double-click helper (after Python is installed)
```
