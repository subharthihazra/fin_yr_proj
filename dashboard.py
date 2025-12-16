import streamlit as st
import subprocess
import re
import pandas as pd
import matplotlib.pyplot as plt
import os
import glob

# --- CONFIGURATION ---
st.set_page_config(page_title="Fog Computing Simulator", layout="wide")
st.title("☁️ IoT-Fog-Cloud Offloading Simulator")

# --- SIDEBAR ---
st.sidebar.header("1. Strategy Selection")
algo_options = {
    "Cloud Only": "0",
    "Firefly Algo": "1",
    "Genetic Algo": "2",
    "Edgewards": "3"
}
selected_algo_name = st.sidebar.selectbox("Offloading Strategy", list(algo_options.keys()))
selected_mode = algo_options[selected_algo_name]

st.sidebar.divider()
st.sidebar.header("2. Simulation Parameters")

num_depts = st.sidebar.slider("Number of Departments", 1, 10, 3)
num_mobiles = st.sidebar.slider("Mobiles per Dept", 1, 20, 7)
eeg_time = st.sidebar.slider("Transmission Time (ms)", 1.0, 20.0, 5.0, step=0.5)

run_btn = st.sidebar.button("🚀 Run Single Simulation")

# --- EXECUTION ENGINE ---
def run_java_simulation(mode, depts, mobiles, eeg):
    base_dir = os.path.abspath("iFogSim")
    if not os.path.exists(base_dir): return "ERROR: iFogSim folder not found."
    
    bin_dir = os.path.join(base_dir, "bin")
    jars_dir = os.path.join(base_dir, "jars")
    jar_pattern = os.path.join(jars_dir, "**", "*.jar")
    jar_files = glob.glob(jar_pattern, recursive=True)
    if not jar_files: return "ERROR: No JARs found."
    
    classpath = ":".join([bin_dir] + jar_files)

    cmd = ["java", "-cp", classpath, "org.fog.test.perfeval.VRGameFog", 
           str(mode), str(depts), str(mobiles), str(eeg)]

    try:
        process = subprocess.run(cmd, capture_output=True, text=True, check=True, cwd=base_dir)
        return process.stdout
    except subprocess.CalledProcessError as e:
        return f"JAVA ERROR:\n{e.stderr}"

# --- UPDATED PARSER (Matches your Logs Exactly) ---
def parse_results(log_text):
    data = {}
    
    # 1. Latency
    lat = re.search(r"\[EEG.*?\] ---> ([\d\.]+)", log_text)
    data['Latency'] = float(lat.group(1)) if lat else 0.0
    
    # 2. Total Energy (Sum of all devices if not explicitly printed, but usually Java prints Total)
    # We will grab specific lines you pasted
    
    # Cloud Energy
    c_eng = re.search(r"cloud : Energy Consumed = ([\d\.]+)", log_text)
    data['Cloud Energy'] = float(c_eng.group(1)) if c_eng else 0.0
    
    # Network Usage
    net = re.search(r"Total network usage = ([\d\.]+)", log_text)
    data['Network Usage'] = float(net.group(1)) if net else 0.0

    # Cloud Cost
    cost = re.search(r"Cost of execution in cloud = ([\d\.]+)", log_text)
    data['Cloud Cost'] = float(cost.group(1)) if cost else 0.0
    
    return data

# --- MAIN LOGIC ---

# A. SINGLE RUN
if run_btn:
    with st.spinner(f"Running {selected_algo_name}..."):
        logs = run_java_simulation(selected_mode, num_depts, num_mobiles, eeg_time)
        results = parse_results(logs)

    # Metrics Row
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Latency", f"{results['Latency']:.2f} ms")
    c2.metric("Network Usage", f"{results['Network Usage']:.0f}")
    c3.metric("Cloud Energy", f"{results['Cloud Energy']:.2f} J")
    c4.metric("Cloud Cost", f"${results['Cloud Cost']:.2f}")

    with st.expander("Show Raw Logs"):
        st.text(logs)

# B. BENCHMARK COMPARISON
st.divider()
st.subheader("📊 Comparative Analysis")

if st.button("🏆 Run All & Plot Everything"):
    all_results = []
    progress_bar = st.progress(0)
    
    for i, (name, mode) in enumerate(algo_options.items()):
        with st.spinner(f"Simulating {name}..."):
            logs = run_java_simulation(mode, num_depts, num_mobiles, eeg_time)
            res = parse_results(logs)
            res['Algorithm'] = name
            all_results.append(res)
        progress_bar.progress((i + 1) / len(algo_options))
        
    df = pd.DataFrame(all_results)
    
    # --- PLOTTING GRID (2x2) ---
    # We create 4 subplots to show all variables
    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Performance Benchmarking', fontsize=16)
    
    colors = ['#95a5a6', '#2ecc71', '#3498db', '#e74c3c'] # Grey, Green, Blue, Red
    
    # 1. Latency Plot
    axs[0, 0].bar(df['Algorithm'], df['Latency'], color=colors)
    axs[0, 0].set_title("Loop Latency (ms)")
    axs[0, 0].set_ylabel("Time (ms)")
    axs[0, 0].grid(axis='y', linestyle='--', alpha=0.5)

    # 2. Network Usage Plot
    axs[0, 1].bar(df['Algorithm'], df['Network Usage'], color=colors)
    axs[0, 1].set_title("Total Network Usage")
    axs[0, 1].set_ylabel("Volume (Bytes)")
    axs[0, 1].grid(axis='y', linestyle='--', alpha=0.5)

    # 3. Cloud Energy Plot
    axs[1, 0].bar(df['Algorithm'], df['Cloud Energy'], color=colors)
    axs[1, 0].set_title("Cloud Energy Consumed")
    axs[1, 0].set_ylabel("Energy (Joules)")
    axs[1, 0].grid(axis='y', linestyle='--', alpha=0.5)

    # 4. Cloud Cost Plot
    axs[1, 1].bar(df['Algorithm'], df['Cloud Cost'], color=colors)
    axs[1, 1].set_title("Cost of Execution in Cloud")
    axs[1, 1].set_ylabel("Cost")
    axs[1, 1].grid(axis='y', linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Data Table
    st.dataframe(df.style.highlight_min(axis=0, color='lightgreen'))