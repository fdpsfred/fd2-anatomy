# Ghidra MCP AI Workflow Prompts

Prompts for reverse engineering binary code in Ghidra using MCP tools. They came with the Ghidra MCP server.

This project's rules come first: names follow `CLAUDE.md` and `rebuild_info/src_conventions.md`, not the Hungarian notation and PascalCase these files use. The differences are listed in [SKILL.md](SKILL.md)「In this project」.

## Start Here

| Goal | Prompt | Description |
|------|--------|-------------|
| **Document a function** | [FUNCTION_DOC_WORKFLOW_V5.md](FUNCTION_DOC_WORKFLOW_V5.md) | Primary workflow. 5-step process with type auditing and verification scoring. |
| **Find undiscovered code** | [ORPHANED_CODE_DISCOVERY_WORKFLOW.md](ORPHANED_CODE_DISCOVERY_WORKFLOW.md) | Automated scanner for functions hiding in gaps between known code. |
| **Investigate data types** | [DATA_TYPE_INVESTIGATION_QUICK.md](DATA_TYPE_INVESTIGATION_QUICK.md) | Structure discovery and field analysis. |

## Function Documentation (V5 Workflow)

The V5 workflow is the current standard; `QUICK_START_PROMPT.md` is the older single-prompt version.

**Key features:**
- Strict ordering (naming/typing BEFORE comments)
- Batch operations (`rename_variables` dict, `batch_set_comments`)
- Type audit checking actual storage types, not decompiler display types
- Verification scoring via `analyze_function_completeness`

### Supporting References

| File | Purpose |
|------|---------|
| [STRING_LABELING_CONVENTION.md](STRING_LABELING_CONVENTION.md) | Hungarian notation for string labels |
| [TOOL_USAGE_GUIDE.md](TOOL_USAGE_GUIDE.md) | MCP tool reference and usage patterns |
| [PLATE_COMMENT_EXAMPLES.md](PLATE_COMMENT_EXAMPLES.md) | Worked plate comments |
| [FUNCTION_DOC_WORKFLOW_V5_BATCH.md](FUNCTION_DOC_WORKFLOW_V5_BATCH.md) | Running V5 over many functions with subagents |
| [CUSTOMIZING_CONVENTIONS.md](CUSTOMIZING_CONVENTIONS.md) | Changing the naming checks of the MCP server |

## Data Analysis Workflows

| File | Purpose |
|------|---------|
| [DATA_TYPE_INVESTIGATION_QUICK.md](DATA_TYPE_INVESTIGATION_QUICK.md) | Structure discovery for simple types |
| [DATA_SECTION_WORKFLOW.md](DATA_SECTION_WORKFLOW.md) | Workflow for .data/.rdata section analysis |
| [GLOBAL_DATA_ANALYSIS_WORKFLOW.md](GLOBAL_DATA_ANALYSIS_WORKFLOW.md) | Global data naming and analysis |
