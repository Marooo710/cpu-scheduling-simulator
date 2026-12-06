"""Streamlit front end for the CPU Process Scheduling Simulator."""
import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scheduler import ALGORITHMS, SAMPLE_PROCESSES, Process, compare_all, simulate

st.set_page_config(page_title="CPU Scheduling Lab", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family: Inter, sans-serif;}
.stApp {background: #0b1221; color: #f0f6ff;}
[data-testid="stSidebar"] {background: #101c31;}
[data-testid="stMetric"] {background: #14233a; border: 1px solid #273c59; border-radius: 14px; padding: 15px;}
[data-testid="stMetricLabel"] {color: #a8c0dc;}
h1, h2, h3 {color: #f0f6ff !important;}
.subtitle {color: #aabbd4; margin-top: -12px; margin-bottom: 22px;}
.hero {padding: 24px 28px; border: 1px solid #284e77; border-radius: 20px; background: linear-gradient(115deg,#172b4d,#0b243a); margin-bottom: 18px;}
.hero h1 {margin: 0; font-size: 2.1rem;}
.hero p {color:#b9d6f1; margin-bottom:0;}
.info {border-left: 3px solid #3ca7ee; padding: 8px 14px; background:#102840; border-radius: 5px;}
.small {color:#9ab4ce; font-size:13px;}
</style>
""", unsafe_allow_html=True)

ALGO_HELP = {
    ALGORITHMS[0]: "Runs the earliest arriving process first. Once started, a process runs until completion.",
    ALGORITHMS[1]: "Among ready processes, selects the shortest burst. Non-preemptive.",
    ALGORITHMS[2]: "Always runs the ready process with the shortest remaining CPU time. Can preempt.",
    ALGORITHMS[3]: "Runs the ready process with the highest priority (lowest number). Non-preemptive.",
    ALGORITHMS[4]: "Runs the highest-priority ready process each time unit. Can preempt.",
    ALGORITHMS[5]: "Cycles through ready processes, giving each up to one time quantum per turn.",
}

if "process_df" not in st.session_state:
    st.session_state.process_editor_version = 0
    st.session_state.process_df = pd.DataFrame([
        {"Process ID": p.pid, "Arrival Time": p.arrival, "Burst Time": p.burst, "Priority": p.priority}
        for p in SAMPLE_PROCESSES
    ])

with st.sidebar:
    st.title("⚙️ Simulation Control")
    st.caption("Operating Systems • CPU Scheduling")
    algorithm = st.selectbox("Scheduling Algorithm", ALGORITHMS, index=4)
    quantum = st.number_input("Round Robin Time Quantum", min_value=1, max_value=1000, value=2, step=1,
                              help="Used by Round Robin only.")
    st.divider()
    st.markdown("**Example datasets**")
    if st.button("↺ Load sample processes", use_container_width=True):
        st.session_state.process_df = pd.DataFrame([
            {"Process ID": p.pid, "Arrival Time": p.arrival, "Burst Time": p.burst, "Priority": p.priority}
            for p in SAMPLE_PROCESSES
        ])
        st.session_state.process_editor_version += 1
        st.rerun()
    if st.button("＋ Start empty", use_container_width=True):
        st.session_state.process_df = pd.DataFrame([{"Process ID":"P1", "Arrival Time":0,"Burst Time":1,"Priority":1}])
        st.session_state.process_editor_version += 1
        st.rerun()
    st.divider()
    st.caption("Priority rule: 1 = highest priority")
    st.caption("Time values are integer units. Context-switch overhead = 0.")

st.markdown('<div class="hero"><h1>◈ CPU Scheduling Lab</h1><p>Visualize CPU scheduling decisions, compare algorithms, and explore how processes share processor time.</p></div>', unsafe_allow_html=True)
input_tab, simulation_tab, comparison_tab, learn_tab = st.tabs(["🧩 Process Setup", "📊 Simulation", "🏁 Algorithm Comparison", "📚 Learn & Guide"])

with input_tab:
    st.subheader("Configure your processes")
    st.markdown('<p class="subtitle">Edit the table below. Add and remove rows directly using the table editor.</p>', unsafe_allow_html=True)
    edited = st.data_editor(
        st.session_state.process_df,
        key=f"process_editor_{st.session_state.process_editor_version}",
        num_rows="dynamic", use_container_width=True, hide_index=True,
        column_config={
            "Process ID": st.column_config.TextColumn("Process ID", required=True, help="Unique ID, such as P1"),
            "Arrival Time": st.column_config.NumberColumn("Arrival Time", min_value=0, max_value=1000, step=1, required=True),
            "Burst Time": st.column_config.NumberColumn("Burst Time", min_value=1, max_value=1000, step=1, required=True),
            "Priority": st.column_config.NumberColumn("Priority", min_value=1, max_value=100, step=1, required=True),
        },
    )
    st.info("Add any process with a unique ID. Arrival Time = when it enters the ready queue; Burst Time = CPU execution needed.")


def read_processes(df):
    if df.empty:
        raise ValueError("You need at least one process.")
    if df.isna().any().any():
        raise ValueError("Complete every cell in the process table.")
    result = []
    for _, row in df.iterrows():
        result.append(Process(str(row["Process ID"]).strip(), int(row["Arrival Time"]),
                              int(row["Burst Time"]), int(row["Priority"])))
    return result


def gantt_chart(timeline):
    names = list(dict.fromkeys(x["pid"] for x in timeline))
    palette = ["#48b5fc", "#b995ff", "#33d6b4", "#ffbb5c", "#ff7da4", "#76db73", "#d9a3fa"]
    colors = {pid: ("#53657c" if pid == "IDLE" else palette[i % len(palette)]) for i, pid in enumerate(names)}
    fig = go.Figure()
    for x in timeline:
        duration = x["end"] - x["start"]
        fig.add_trace(go.Bar(
            x=[duration], y=["CPU"], base=[x["start"]], orientation="h",
            marker=dict(color=colors[x["pid"]], line=dict(color="#0b1221", width=2)),
            text=[f'{x["pid"]} ({x["start"]}–{x["end"]})'], textposition="inside",
            insidetextanchor="middle", textfont=dict(color="#0b1221", size=12),
            customdata=[[x["pid"], x["start"], x["end"], duration]],
            hovertemplate="Process: %{customdata[0]}<br>Start: %{customdata[1]}<br>Finish: %{customdata[2]}<br>Duration: %{customdata[3]}<extra></extra>",
            showlegend=False,
        ))
    max_time = max(x["end"] for x in timeline)
    fig.update_layout(
        height=190, margin=dict(l=10, r=20, t=22, b=15),
        paper_bgcolor="#14233a", plot_bgcolor="#14233a", font=dict(color="#d8e9ff"),
        xaxis=dict(title="Time Units", range=[0, max_time + 0.3], dtick=1 if max_time <= 35 else None, gridcolor="#2c3b53", zeroline=False),
        yaxis=dict(showgrid=False, fixedrange=True), barmode="overlay",
    )
    return fig


def csv_download(rows):
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")

try:
    processes = read_processes(edited)
    result = simulate(processes, algorithm, int(quantum))
    comparisons = compare_all(processes, int(quantum))
    error = None
except (ValueError, TypeError, OverflowError) as exc:
    result, comparisons, error = None, None, str(exc)

with simulation_tab:
    st.subheader("Live schedule results")
    st.markdown(f'<div class="info">{ALGO_HELP[algorithm]}</div>', unsafe_allow_html=True)
    if error:
        st.error(error)
    else:
        stats = result["stats"]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Avg. Waiting", f'{stats["Average Waiting"]:.2f} units')
        c2.metric("Avg. Turnaround", f'{stats["Average Turnaround"]:.2f} units')
        c3.metric("CPU Utilization", f'{stats["CPU Utilization"]:.1f}%')
        c4.metric("Context Switches", str(stats["Context Switches"]))
        st.markdown("### Gantt chart")
        st.plotly_chart(gantt_chart(result["timeline"]), use_container_width=True)
        st.caption("A grey IDLE block means no process has arrived yet. Adjacent time slices of the same process are merged visually.")
        st.markdown("### Per-process performance")
        st.dataframe(pd.DataFrame(result["rows"]), use_container_width=True, hide_index=True)
        col1, col2, col3 = st.columns(3)
        col1.metric("Avg. Response", f'{stats["Average Response"]:.2f} units')
        col2.metric("Throughput", f'{stats["Throughput"]:.3f} proc/unit')
        col3.metric("Finish Time", f'{stats["Total Time"]} units')
        st.download_button("⬇ Download Process Metrics (CSV)", csv_download(result["rows"]),
                           file_name="process_metrics.csv", mime="text/csv")

with comparison_tab:
    st.subheader("Compare all six scheduling strategies")
    if error:
        st.error(error)
    else:
        summary = []
        for entry in comparisons:
            row = {"Algorithm": entry["algorithm"]}
            row.update(entry["stats"])
            summary.append(row)
        comparison_df = pd.DataFrame(summary)
        st.dataframe(comparison_df.style.format({
            "Average Waiting":"{:.2f}", "Average Turnaround":"{:.2f}", "Average Response":"{:.2f}",
            "CPU Utilization":"{:.1f}%", "Throughput":"{:.3f}"}), use_container_width=True, hide_index=True)
        metric = st.selectbox("Compare by metric", ["Average Waiting", "Average Turnaround", "Average Response", "Context Switches", "CPU Utilization", "Throughput"])
        fig = go.Figure(go.Bar(x=comparison_df[metric], y=comparison_df["Algorithm"], orientation="h",
                               marker=dict(color="#48b5fc"), text=comparison_df[metric].round(2), textposition="outside"))
        fig.update_layout(height=360, margin=dict(l=10, r=30, t=15, b=35),
                          paper_bgcolor="#14233a", plot_bgcolor="#14233a", font=dict(color="#d8e9ff"),
                          xaxis=dict(gridcolor="#2c3b53"), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)
        if metric in ("CPU Utilization", "Throughput"):
            best = comparison_df.loc[comparison_df[metric].idxmax(), "Algorithm"]
            st.success(f"Highest {metric}: {best}. Higher is better for this metric.")
        else:
            best = comparison_df.loc[comparison_df[metric].idxmin(), "Algorithm"]
            st.success(f"Lowest {metric}: {best}. Lower is generally better for this metric.")
        st.caption("Results depend on the chosen processes, arrival times, priorities, and time quantum. No algorithm is always best.")
        st.download_button("⬇ Download Comparison (CSV)", csv_download(summary),
                           file_name="algorithm_comparison.csv", mime="text/csv")

with learn_tab:
    st.subheader("Understand CPU scheduling")
    st.markdown("""
CPU scheduling selects which process runs on a **single CPU** from the ready queue.

| Term | Definition |
|---|---|
| Arrival Time (AT) | Time when a process enters the system |
| Burst Time (BT) | CPU time required to execute a process |
| Completion Time (CT) | Time when a process finishes execution |
| Turnaround Time (TAT) | `CT - AT` |
| Waiting Time (WT) | `TAT - BT` |
| Response Time (RT) | `First Start - AT` |
| Throughput | `Number of processes / Total time` |
| CPU Utilization | `(CPU busy time / Total time) × 100` |

**Non-preemptive:** A running process completes before the scheduler picks another process.

**Preemptive:** A running process can be interrupted when a more eligible process arrives or its quantum expires.

**Tie-breaking:** The simulator uses arrival time, then original table order when otherwise tied.

**Assumptions:** One CPU, no I/O blocking, no context-switch overhead, integer time units, and fixed priorities (no aging). These make the behavior deterministic and easy to study.
""")
    for name, explanation in ALGO_HELP.items():
        with st.expander(name):
            st.write(explanation)
    st.markdown("**Example:** P1 arrives at 0 with burst 5; P2 arrives at 1 with burst 2. Under FCFS, P1 runs 0–5, then P2 5–7. Under SRTF, P1 runs 0–1, P2 runs 1–3, then P1 3–7.")
    st.markdown("Built for an Operating Systems course project. All scheduling decisions are calculated locally in Python.")
