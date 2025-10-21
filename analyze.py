import subprocess
import pandas as pd
import re
import os
import sys


def extract_address(symbol_str):
    if pd.isna(symbol_str):
        return None
    match = re.search(r'0x[0-9a-fA-F]+', str(symbol_str))
    if match:
        return int(match.group(0), 16)
    return None

PERF_DATA_FILE = "perf.data"
INTERMEDIATE_CSV = "temp_perf_report.csv"
OUTPUT_FILE = "hugepages.txt"
TWO_MB = 2 * 1024 * 1024

if not os.path.exists(PERF_DATA_FILE):
    print(f"Error: '{PERF_DATA_FILE}' not found.")
    sys.exit()

perf_command = [
    "sudo", "perf", "mem", "report",
    "-x,", "--stdio",
    "-i", PERF_DATA_FILE
]


try:
    with open(INTERMEDIATE_CSV, "w") as csv_file:
        result = subprocess.run(
            perf_command,
            check=True,
            stdout=csv_file,
            stderr=subprocess.PIPE,
            text=True
        )
except (subprocess.CalledProcessError, FileNotFoundError) as e:
    print("Error executing perf command. Ensure 'perf' is installed and you have sudo privileges.", file=sys.stderr)
    if hasattr(e, 'stderr'):
        print(f"Perf Error: {e.stderr}", file=sys.stderr)
    sys.exit(1)

try:
    col_names = [
        'Overhead', 'Samples', 'Local Weight', 'Memory access', 'Symbol',
        'Shared Object', 'Data Symbol', 'Data Object', 'Snoop', 'TLB access',
        'Locked', 'Blocked', 'Local INSTR Latency', 'Local Retire Latency'
    ]
    df = pd.read_csv(
        INTERMEDIATE_CSV,
        sep=r'\s*,\s*',
        engine='python',
        names=col_names,
        header=None,
        skiprows=1
    )

    df_filtered = df[df['Shared Object'] != '[kernel.kallsyms]'].copy()
    df_misses = df_filtered[df_filtered['TLB access'].str.contains('L2 miss', na=False)].copy()

    df_misses['address'] = df_misses['Data Symbol'].apply(extract_address)
    df_misses.dropna(subset=['address'], inplace=True)
    df_misses['address'] = df_misses['address'].astype(int)
    
    df_misses['region_start'] = (df_misses['address'] // TWO_MB) * TWO_MB

    region_counts = df_misses.groupby('region_start').size()
    sorted_regions = region_counts.sort_values(ascending=False)

    with open(OUTPUT_FILE, 'w') as f:
        for address in sorted_regions.index:
            f.write(f"{address}\n")

    print(f"Optimal regions saved to '{OUTPUT_FILE}'.")

finally:
    if os.path.exists(INTERMEDIATE_CSV):
        os.remove(INTERMEDIATE_CSV)