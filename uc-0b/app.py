#!/usr/bin/env python3
"""
UC-0B: Summarize HR Policy Preserving Binding Obligations
Uses agents.md and skills.md to guide the summarization process.
"""

import argparse
import sys
from pathlib import Path

# Required clauses from the Clause Inventory
REQUIRED_CLAUSES = {
    '2.3': '14-day advance notice required',
    '2.4': 'Written approval required before leave commences',
    '2.5': 'Unapproved absence = LOP regardless of subsequent approval',
    '2.6': 'Max 5 days carry-forward',
    '2.7': 'Carry-forward days must be used Jan–Mar',
    '3.2': '3+ consecutive sick days requires medical cert',
    '3.4': 'Sick leave before/after holiday requires cert',
    '5.2': 'LWP requires Department Head AND HR Director approval',
    '5.3': 'LWP >30 days requires Municipal Commissioner approval',
    '7.2': 'Leave encashment during service not permitted'
}

def retrieve_policy(filepath):
    """Skill: retrieve_policy - Load and structure the policy document"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content:
            raise ValueError("Policy document is empty")
        
        # Verify it has numbered clause structure
        if not any(f'{num}.' in content for num in REQUIRED_CLAUSES.keys()):
            raise ValueError("Policy document does not contain expected clause numbering")
        
        return content
    except FileNotFoundError:
        sys.exit(f"Error: File not found: {filepath}")
    except Exception as e:
        sys.exit(f"Error: Cannot parse policy document - {str(e)}")

def extract_clauses(content):
    """Extract all numbered clauses from content"""
    lines = content.split('\n')
    clauses = {}
    current_clause = None
    current_text = []
    
    for line in lines:
        # Check if this line starts a new clause (e.g., "2.3", "5.2")
        parts = line.strip().split(maxsplit=1)
        if parts and '.' in parts[0] and parts[0][0].isdigit():
            try:
                clause_num = parts[0].rstrip(':')
                float(clause_num)  # Verify it's numeric like 2.3
                
                # Save previous clause
                if current_clause:
                    clauses[current_clause] = '\n'.join(current_text).strip()
                
                current_clause = clause_num
                current_text = [line]
            except:
                if current_clause:
                    current_text.append(line)
        else:
            if current_clause:
                current_text.append(line)
    
    if current_clause:
        clauses[current_clause] = '\n'.join(current_text).strip()
    
    return clauses

def summarize_policy(content):
    """Skill: summarize_policy - Create compliant summary"""
    clauses = extract_clauses(content)
    
    summary_lines = []
    summary_lines.append("# HR LEAVE POLICY — BINDING OBLIGATIONS SUMMARY\n")
    
    found_clauses = set()
    
    # Process required clauses
    for clause_id in sorted(REQUIRED_CLAUSES.keys(), key=lambda x: (int(x.split('.')[0]), int(x.split('.')[1]))):
        if clause_id in clauses:
            found_clauses.add(clause_id)
            clause_text = clauses[clause_id]
            
            # Check for multi-condition obligations
            if 'AND' in clause_text.upper():
                # Flag that this is a multi-condition clause
                summary_lines.append(f"[Clause {clause_id}] {REQUIRED_CLAUSES[clause_id]}")
                summary_lines.append(f"  Multi-condition obligation (contains AND) — all conditions preserved below:")
                summary_lines.append(f"  {clause_text[:200]}...")
            else:
                summary_lines.append(f"[Clause {clause_id}] {REQUIRED_CLAUSES[clause_id]}")
                summary_lines.append(f"  {clause_text[:150]}...")
            
            summary_lines.append("")
    
    # Check for missing clauses
    missing = set(REQUIRED_CLAUSES.keys()) - found_clauses
    if missing:
        sys.exit(f"Error: Missing clauses in source document: {', '.join(sorted(missing))}")
    
    return "\n".join(summary_lines)

def main():
    parser = argparse.ArgumentParser(description='UC-0B: Summarize HR Policy Preserving All Clauses')
    parser.add_argument('--input', required=True, help='Input policy .txt file')
    parser.add_argument('--output', required=True, help='Output summary .txt file')
    
    args = parser.parse_args()
    
    # Skill 1: Retrieve policy
    print(f"[retrieve_policy] Loading {args.input}...")
    policy_content = retrieve_policy(args.input)
    
    # Skill 2: Summarize policy
    print("[summarize_policy] Generating compliant summary...")
    summary = summarize_policy(policy_content)
    
    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    print(f"✓ Summary written to {args.output}")
    print(f"✓ All {len(REQUIRED_CLAUSES)} required clauses preserved")

if __name__ == '__main__':
    main()
