#!/usr/bin/env python3
"""
Visualize timer entries from CSV file.
Creates a timeline visualization with threads on Y-axis and time on X-axis.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import re
import sys
from pathlib import Path


def parse_thread_id(thread_str):
    """Extract thread ID number from ThreadId(X) string."""
    match = re.search(r'ThreadId\((\d+)\)', str(thread_str))
    if match:
        return int(match.group(1))
    return 0


def load_data(filepath):
    """Load timer entries from CSV file."""
    df = pd.read_csv(filepath)
    
    # Parse thread IDs
    df['thread_num'] = df['thread_id'].apply(parse_thread_id)
    
    # Separate summary and execution entries
    summary_keys = ['block_01_start_to_prewarm_started', 
                    'block_02_start_to_txn_execution_finished',
                    'block_03_start_to_prewarm_stopped',
                    'block_04_start_to_state_root_finished',
                    'block_05_start_to_finished']
    
    summary_df = df[df['key'].isin(summary_keys)].copy()
    execution_df = df[~df['key'].isin(summary_keys)].copy()
    
    return summary_df, execution_df


def calculate_statistics(summary_df, execution_df):
    """Calculate various statistics from the data."""
    stats = {}
    
    # Find the earliest start time to normalize
    min_time = execution_df['start_time_nanos'].min()
    max_time = execution_df['end_time_nanos'].max()
    total_duration_ns = max_time - min_time
    
    # Convert to milliseconds for readability
    stats['total_duration_ms'] = total_duration_ns / 1_000_000
    
    # Count transactions
    stats['total_transactions'] = len(execution_df[execution_df['key'] == 'block_txn_execute_one'])
    
    # Total transaction execution time
    txn_df = execution_df[execution_df['key'] == 'block_txn_execute_one']
    stats['total_txn_time_ns'] = txn_df['duration_nanos'].sum()
    stats['total_txn_time_ms'] = stats['total_txn_time_ns'] / 1_000_000
    stats['avg_txn_time_ms'] = stats['total_txn_time_ms'] / stats['total_transactions'] if stats['total_transactions'] > 0 else 0
    
    # Multiproof statistics
    multiproof_df = execution_df[execution_df['key'] == 'spawn_multiproof']
    stats['total_multiproofs'] = len(multiproof_df)
    stats['total_multiproof_time_ns'] = multiproof_df['duration_nanos'].sum()
    stats['total_multiproof_time_ms'] = stats['total_multiproof_time_ns'] / 1_000_000
    stats['avg_multiproof_time_ms'] = stats['total_multiproof_time_ms'] / stats['total_multiproofs'] if stats['total_multiproofs'] > 0 else 0
    
    # Other key statistics
    stats['total_multiproof_channel_submit'] = len(execution_df[execution_df['key'] == 'spawn_multiproof_channel_submit'])
    stats['total_multiproof_outer'] = len(execution_df[execution_df['key'] == 'spawn_multiproof_outer'])
    stats['total_multiproof_thread_wait'] = len(execution_df[execution_df['key'] == 'spawn_multiproof_thread_wait'])
    
    # Unique threads
    stats['unique_threads'] = execution_df['thread_num'].nunique()
    
    # Summary information
    if len(summary_df) > 0:
        stats['block_start_time_ns'] = summary_df[summary_df['key'] == 'block_01_start_to_prewarm_started']['start_time_nanos'].iloc[0]
        stats['block_finish_time_ns'] = summary_df[summary_df['key'] == 'block_05_start_to_finished']['end_time_nanos'].iloc[0]
        stats['block_total_time_ms'] = (stats['block_finish_time_ns'] - stats['block_start_time_ns']) / 1_000_000
    
    return stats, min_time


def create_visualization(execution_df, summary_df, min_time, stats, output_file='timer_visualization.png'):
    """Create timeline visualization."""
    
    # Normalize times relative to min_time (convert to milliseconds)
    execution_df = execution_df.copy()
    execution_df['start_ms'] = (execution_df['start_time_nanos'] - min_time) / 1_000_000
    execution_df['end_ms'] = (execution_df['end_time_nanos'] - min_time) / 1_000_000
    execution_df['duration_ms'] = execution_df['duration_nanos'] / 1_000_000
    
    # Get unique keys and assign colors
    unique_keys = execution_df['key'].unique()
    colors = plt.cm.tab20(np.linspace(0, 1, len(unique_keys)))
    key_colors = dict(zip(unique_keys, colors))
    
    # Get unique threads and sort them
    unique_threads = sorted(execution_df['thread_num'].unique())
    thread_y_positions = {tid: i for i, tid in enumerate(unique_threads)}
    
    # Create figure with subplots
    fig = plt.figure(figsize=(20, 12))
    gs = fig.add_gridspec(2, 1, height_ratios=[1, 0.3], hspace=0.3)
    
    # Main timeline plot
    ax1 = fig.add_subplot(gs[0])
    
    # Plot each entry as a horizontal bar
    for _, row in execution_df.iterrows():
        thread_id = row['thread_num']
        y_pos = thread_y_positions[thread_id]
        start = row['start_ms']
        end = row['end_ms']
        key = row['key']
        color = key_colors[key]
        
        # Draw horizontal bar
        ax1.barh(y_pos, end - start, left=start, height=0.8, 
                color=color, alpha=0.7, edgecolor='black', linewidth=0.5)
    
    # Add summary markers if available
    if len(summary_df) > 0:
        summary_start = (summary_df['start_time_nanos'].min() - min_time) / 1_000_000
        summary_end = (summary_df['end_time_nanos'].max() - min_time) / 1_000_000
        
        # Add vertical lines for key milestones
        for _, row in summary_df.iterrows():
            time_ms = (row['end_time_nanos'] - min_time) / 1_000_000
            ax1.axvline(x=time_ms, color='red', linestyle='--', alpha=0.5, linewidth=1)
            # Add label
            key_short = row['key'].replace('block_', '').replace('_', ' ').title()
            ax1.text(time_ms, len(unique_threads) - 1, key_short, 
                    rotation=90, verticalalignment='bottom', fontsize=8, color='red')
    
    # Customize main plot
    ax1.set_yticks(range(len(unique_threads)))
    ax1.set_yticklabels([f'Thread {tid}' for tid in unique_threads])
    ax1.set_xlabel('Time (milliseconds)', fontsize=12)
    ax1.set_ylabel('Thread ID', fontsize=12)
    ax1.set_title('Timer Entries Timeline Visualization', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='x')
    ax1.set_xlim(left=0)
    
    # Create legend
    legend_elements = [mpatches.Patch(facecolor=key_colors[key], alpha=0.7, label=key) 
                      for key in sorted(unique_keys)]
    ax1.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1.02, 1), 
              fontsize=8, framealpha=0.9)
    
    # Statistics text box
    ax2 = fig.add_subplot(gs[1])
    ax2.axis('off')
    
    stats_text = f"""
    Execution Statistics:
    {'='*60}
    Total Duration: {stats['total_duration_ms']:.2f} ms
    Block Total Time: {stats.get('block_total_time_ms', 0):.2f} ms
    
    Transactions:
      Total Transactions Executed: {stats['total_transactions']}
      Total Transaction Time: {stats['total_txn_time_ms']:.2f} ms
      Average Transaction Time: {stats['avg_txn_time_ms']:.2f} ms
    
    Multiproof:
      Total Multiproofs: {stats['total_multiproofs']}
      Total Multiproof Time: {stats['total_multiproof_time_ms']:.2f} ms
      Average Multiproof Time: {stats['avg_multiproof_time_ms']:.2f} ms
      Multiproof Channel Submits: {stats['total_multiproof_channel_submit']}
      Multiproof Outer Operations: {stats['total_multiproof_outer']}
      Multiproof Thread Waits: {stats['total_multiproof_thread_wait']}
    
    Threads:
      Unique Threads: {stats['unique_threads']}
    """
    
    ax2.text(0.05, 0.95, stats_text, transform=ax2.transAxes,
            fontsize=10, verticalalignment='top', family='monospace',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.subplots_adjust(left=0.08, right=0.85, top=0.95, bottom=0.05, hspace=0.3)
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Visualization saved to {output_file}")
    
    return fig


def print_statistics(stats):
    """Print statistics to console."""
    print("\n" + "="*60)
    print("EXECUTION STATISTICS")
    print("="*60)
    print(f"Total Duration: {stats['total_duration_ms']:.2f} ms")
    if 'block_total_time_ms' in stats:
        print(f"Block Total Time: {stats['block_total_time_ms']:.2f} ms")
    print()
    print("Transactions:")
    print(f"  Total Transactions Executed: {stats['total_transactions']}")
    print(f"  Total Transaction Time: {stats['total_txn_time_ms']:.2f} ms")
    print(f"  Average Transaction Time: {stats['avg_txn_time_ms']:.2f} ms")
    print()
    print("Multiproof:")
    print(f"  Total Multiproofs: {stats['total_multiproofs']}")
    print(f"  Total Multiproof Time: {stats['total_multiproof_time_ms']:.2f} ms")
    print(f"  Average Multiproof Time: {stats['avg_multiproof_time_ms']:.2f} ms")
    print(f"  Multiproof Channel Submits: {stats['total_multiproof_channel_submit']}")
    print(f"  Multiproof Outer Operations: {stats['total_multiproof_outer']}")
    print(f"  Multiproof Thread Waits: {stats['total_multiproof_thread_wait']}")
    print()
    print(f"Unique Threads: {stats['unique_threads']}")
    print("="*60 + "\n")


def main():
    """Main function."""
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        input_file = 'timer_entries_1768321363.txt'
    
    if not Path(input_file).exists():
        print(f"Error: File '{input_file}' not found!")
        sys.exit(1)
    
    print(f"Loading data from {input_file}...")
    summary_df, execution_df = load_data(input_file)
    
    print(f"Loaded {len(summary_df)} summary entries and {len(execution_df)} execution entries")
    
    print("Calculating statistics...")
    stats, min_time = calculate_statistics(summary_df, execution_df)
    print_statistics(stats)
    
    print("Creating visualization...")
    output_file = Path(input_file).stem + '_visualization.png'
    create_visualization(execution_df, summary_df, min_time, stats, output_file)
    
    print("Done!")


if __name__ == '__main__':
    main()

