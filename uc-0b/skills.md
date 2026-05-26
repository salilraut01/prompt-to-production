skills:
  - name: retrieve_policy
    description: >
      Loads the HR leave policy .txt file and returns its content as structured numbered sections, preserving clause references and binding obligations.
    input:
      type: filepath
      format: "path to .txt policy document (e.g., ../data/policy-documents/policy_hr_leave.txt)"
    output:
      type: structured_text
      format: "Policy content organized by numbered clauses (2.3, 2.4, 2.5, ...) with binding verbs and conditions preserved"
    error_handling: >
      If the file does not exist, return error "File not found: [path]". If the file is malformed or unreadable, return error "Cannot parse policy document". If the file lacks numbered clause structure, return error "Policy document does not contain expected clause numbering (2.x, 3.x, 5.x)". Never infer missing clauses.

  - name: summarize_policy
    description: >
      Takes the structured policy sections and produces a compliant summary that preserves all clauses, all multi-condition obligations, and zero scope bleed, with clause references and verbatim quotes for clauses that lose meaning.
    input:
      type: structured_text
      format: "Policy content structured by numbered clauses from retrieve_policy skill"
    output:
      type: text
      format: "Summary with all 10 clauses present, each condition preserved, every statement tagged with source clause number (e.g., '(Clause 2.3)'), and [QUOTE] markers for clauses quoted verbatim"
    error_handling: >
      If any of the 10 required clauses cannot be found in the input, return error "Missing clause: [clause number] not found in source document". If a clause contains multi-condition obligations, verify ALL conditions are present in output before returning; if any condition is missing, return error "Incomplete obligation: clause [X] requires [condition A] AND [condition B]; summary only preserved [condition A]". If scope bleed is detected (phrases like 'typically', 'generally', 'standard practice'), return error "Scope bleed detected: phrase '[phrase]' is not in source document — remove or flag as [QUOTE]".
