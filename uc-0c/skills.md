skills:
  - name: load_dataset
    description: >
      Reads the municipality ward-level budget CSV, validates all columns, reports null count and which specific rows contain null actual_spend values, and returns the validated dataset.
    input:
      type: filepath
      format: "path to CSV with columns: period, ward, category, budgeted_amount, actual_spend, notes"
    output:
      type: structured_data
      format: >
        Validated CSV data + metadata report:
        - Total rows: [N]
        - Null actual_spend rows: [N]
        - Null rows list: period | ward | category | reason (from notes)
        - Unique wards: [list]
        - Unique categories: [list]
        - Period range: YYYY-MM to YYYY-MM
    error_handling: >
      If the file does not exist, return error "File not found: [path]". If columns are missing, return error "Missing columns: [column names]". If period format is invalid, return error "Invalid period format in row [N]: expected YYYY-MM". Report every null row explicitly with its reason; never skip or infer. If the dataset is empty, return error "No data rows found".

  - name: compute_growth
    description: >
      Takes a specific ward, category, and growth-type (MoM or YoY), returns a per-period growth table with the formula shown in every row. Flags any nulls in the sequence before computing.
    input:
      type: structured_data + parameters
      format: >
        Validated dataset from load_dataset + three required parameters:
        - ward: string (exact name, e.g., "Ward 1 – Kasba")
        - category: string (exact name, e.g., "Roads & Pothole Repair")
        - growth_type: enum (MoM or YoY; must not be guessed)
    output:
      type: CSV table
      format: >
        period | actual_spend | growth_pct | formula
        2024-02 | [value] | [growth] | (Feb - Jan) / Jan * 100 = [result]%
        ... (per-period rows, never aggregated)
    error_handling: >
      If growth_type is not specified, return error "growth_type required: specify MoM (month-over-month) or YoY (year-over-year)". Do not guess. If ward or category does not match dataset exactly, return error "Ward/category not found: requested '[value]', available: [list]". If the requested ward-category has NO valid (non-null) data for the period, return error "No valid data for this ward-category combination in the specified period". Flag every null in the sequence before computing growth: "NULL FLAG: [period] [reason from notes]"; do not compute growth when either current or previous period is null. Show the formula in every row.
