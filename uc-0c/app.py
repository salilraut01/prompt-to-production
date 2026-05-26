#!/usr/bin/env python3
"""
UC-0C: Calculate Month-over-Month Budget Growth with Explicit Null Handling
Uses agents.md and skills.md to guide the calculation process.
"""

import argparse
import sys
import csv
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

# Reference null rows (known from dataset structure)
NULL_ROWS = [
    ('2024-03', 'Ward 2 – Shivajinagar', 'Drainage & Flooding'),
    ('2024-07', 'Ward 4 – Warje', 'Roads & Pothole Repair'),
    ('2024-11', 'Ward 1 – Kasba', 'Waste Management'),
    ('2024-08', 'Ward 3 – Kothrud', 'Parks & Greening'),
    ('2024-05', 'Ward 5 – Hadapsar', 'Streetlight Maintenance'),
]

def load_dataset(filepath):
    """Skill: load_dataset - Read CSV and validate columns"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        if not rows:
            sys.exit("Error: No data rows found")
        
        # Validate columns
        required_columns = {'period', 'ward', 'category', 'budgeted_amount', 'actual_spend', 'notes'}
        if not required_columns.issubset(set(rows[0].keys())):
            missing = required_columns - set(rows[0].keys())
            sys.exit(f"Error: Missing columns: {', '.join(missing)}")
        
        # Find null rows
        null_rows_found = []
        for row in rows:
            if row.get('actual_spend', '').strip() == '':
                null_rows_found.append({
                    'period': row['period'],
                    'ward': row['ward'],
                    'category': row['category'],
                    'reason': row.get('notes', 'No reason provided')
                })
        
        metadata = {
            'total_rows': len(rows),
            'null_count': len(null_rows_found),
            'null_rows': null_rows_found,
            'unique_wards': sorted(set(row['ward'] for row in rows)),
            'unique_categories': sorted(set(row['category'] for row in rows)),
        }
        
        return rows, metadata
    except FileNotFoundError:
        sys.exit(f"Error: File not found: {filepath}")
    except Exception as e:
        sys.exit(f"Error: Cannot parse dataset - {str(e)}")

def compute_growth(rows, ward, category, growth_type, output_filepath):
    """Skill: compute_growth - Calculate growth with formula shown"""
    if not growth_type:
        sys.exit("Error: growth_type required: specify MoM (month-over-month) or YoY (year-over-year)")
    
    if growth_type not in ['MoM', 'YoY']:
        sys.exit(f"Error: Invalid growth_type '{growth_type}'. Use MoM or YoY")
    
    # Filter for requested ward and category
    filtered = [r for r in rows if r['ward'] == ward and r['category'] == category]
    
    if not filtered:
        sys.exit(f"Error: No data found for ward='{ward}', category='{category}'")
    
    # Sort by period
    filtered.sort(key=lambda r: r['period'])
    
    # Check for nulls
    null_flags = []
    for row in filtered:
        if row.get('actual_spend', '').strip() == '':
            null_flags.append(f"NULL FLAG: {row['period']} - {row.get('notes', 'No reason')}")
    
    # Build growth table
    output_rows = [
        ['period', 'actual_spend_lakh', 'growth_pct', 'formula']
    ]
    
    prev_spend = None
    prev_period = None
    
    for row in filtered:
        period = row['period']
        actual_spend_str = row.get('actual_spend', '').strip()
        
        # Handle null
        if not actual_spend_str:
            output_rows.append([
                period,
                'NULL',
                'N/A',
                f'NULL (Reason: {row.get("notes", "Not specified")})'
            ])
            prev_spend = None
            continue
        
        try:
            actual_spend = float(actual_spend_str)
        except ValueError:
            sys.exit(f"Error: Invalid actual_spend value '{actual_spend_str}' in period {period}")
        
        # Calculate growth
        if prev_spend is not None:
            if growth_type == 'MoM':
                growth = ((actual_spend - prev_spend) / prev_spend * 100) if prev_spend != 0 else 0
                formula = f"({actual_spend} - {prev_spend}) / {prev_spend} * 100 = {growth:.1f}%"
            else:  # YoY
                # Not implemented for this exercise
                growth = 0
                formula = "YoY not implemented in this version"
            
            growth_pct = f"{growth:+.1f}%"
        else:
            growth_pct = "baseline"
            formula = f"First period (no previous for comparison)"
        
        output_rows.append([
            period,
            f"{actual_spend:.1f}",
            growth_pct,
            formula
        ])
        
        prev_spend = actual_spend
        prev_period = period
    
    # Write CSV
    output_path = Path(output_filepath)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(output_rows)
    
    return len(output_rows) - 1, null_flags

def main():
    parser = argparse.ArgumentParser(description='UC-0C: Calculate Budget Growth per Ward/Category')
    parser.add_argument('--input', required=True, help='Input budget CSV file')
    parser.add_argument('--ward', required=True, help='Ward name (exact match)')
    parser.add_argument('--category', required=True, help='Category name (exact match)')
    parser.add_argument('--growth-type', required=True, help='MoM or YoY')
    parser.add_argument('--output', required=True, help='Output CSV file')
    
    args = parser.parse_args()
    
    # Skill 1: Load dataset
    print(f"[load_dataset] Loading {args.input}...")
    rows, metadata = load_dataset(args.input)
    print(f"  Total rows: {metadata['total_rows']}")
    print(f"  Null actual_spend rows: {metadata['null_count']}")
    for null_row in metadata['null_rows'][:3]:
        print(f"    - {null_row['period']} {null_row['ward']} {null_row['category']}: {null_row['reason']}")
    
    # Skill 2: Compute growth
    print(f"\n[compute_growth] Calculating {args.growth_type} for {args.ward} - {args.category}...")
    output_count, null_flags = compute_growth(rows, args.ward, args.category, args.growth_type, args.output)
    
    for flag in null_flags:
        print(f"  {flag}")
    
    print(f"✓ Growth table written to {args.output} ({output_count} periods)")

if __name__ == '__main__':
    main()
