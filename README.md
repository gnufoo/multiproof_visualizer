# Multiproof Visualizer

A Python tool for visualizing timer entries from block execution data. This tool creates timeline visualizations showing thread activity over time, with detailed statistics about transactions, multiproof operations, and execution performance.

## Features

- **Timeline Visualization**: Creates a Gantt chart-style visualization with threads on the Y-axis and time on the X-axis
- **Statistics Calculation**: Computes detailed statistics including:
  - Total execution duration
  - Transaction counts and timing
  - Multiproof operation metrics
  - Thread utilization
- **Summary Markers**: Highlights key block execution milestones
- **Color-Coded Operations**: Different operations are color-coded for easy identification

## Requirements

- Python 3.6+
- pandas >= 1.5.0
- matplotlib >= 3.5.0
- numpy >= 1.21.0
- tqdm >= 4.64.0

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd multiproof_visualizer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the script with a timer entries CSV file:

```bash
python visualize_timers.py <input_file.csv>
```

If no file is specified, it defaults to `timer_entries_1768321363.txt`:

```bash
python visualize_timers.py
```

### Input Format

The input file should be a CSV with the following columns:
- `key`: Operation identifier (e.g., `block_txn_execute_one`, `spawn_multiproof`)
- `block_number`: Block number
- `thread_id`: Thread identifier in format `ThreadId(X)`
- `table_name`: Table name (optional)
- `start_time_nanos`: Start time in nanoseconds
- `end_time_nanos`: End time in nanoseconds
- `duration_nanos`: Duration in nanoseconds

### Output

The script generates:
1. **Console Output**: Detailed statistics printed to the console
2. **Visualization PNG**: A timeline visualization saved as `<input_filename>_visualization.png`

## Statistics Provided

The tool calculates and displays:

- **Execution Metrics**:
  - Total duration
  - Block total time

- **Transaction Metrics**:
  - Total transactions executed
  - Total transaction time
  - Average transaction time

- **Multiproof Metrics**:
  - Total multiproofs
  - Total multiproof time
  - Average multiproof time
  - Multiproof channel submits
  - Multiproof outer operations
  - Multiproof thread waits

- **Thread Metrics**:
  - Unique threads used

## Visualization Details

The visualization includes:
- **Main Timeline**: Horizontal bars showing when each operation runs on each thread
- **Summary Markers**: Red dashed vertical lines marking key block milestones:
  - Block start to prewarm started
  - Block start to transaction execution finished
  - Block start to prewarm stopped
  - Block start to state root finished
  - Block start to finished
- **Legend**: Color-coded legend showing all operation types
- **Statistics Panel**: Summary statistics displayed at the bottom

## Example

```bash
python visualize_timers.py timer_entries_1768321363.txt
```

This will:
1. Load the timer entries from the CSV
2. Calculate statistics
3. Print statistics to console
4. Generate `timer_entries_1768321363_visualization.png`

## Project Structure

```
multiproof_visualizer/
├── visualize_timers.py      # Main visualization script
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── timer_entries_*.txt      # Example input files (CSV format)
```

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

