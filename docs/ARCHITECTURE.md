# Architecture

```mermaid
flowchart TD
    SCH[KiCad schematic] -->|kicad-cli export| NET[Netlist file]
    NET --> PARSE["sexpr.py, netlist.py<br/>parts, pins and nets"]
    PARSE --> FIT["analysis.py<br/>drop unfitted parts, repair pin types"]
    FIT --> RULES["checks.py<br/>connection rules"]
    FIT --> SOLVE["dcbias.py<br/>idle voltage of every net,<br/>as drawn and at power-on"]
    SOLVE --> PHYS["checks_physics.py<br/>compare voltages with pin needs"]
    DB[("parts.json<br/>datasheet limits")] --> PHYS
    RULES --> FIND[Findings]
    PHYS --> FIND
    FIND --> REP["report.py<br/>Markdown, JSON, exit code"]
    FIND -.-> LLM["llm.py<br/>optional Claude pass, never evaluated"]
    LLM -.-> REP
```

The evaluation runs the same analyser on damaged copies of real boards:

```mermaid
flowchart LR
    CLEAN[Clean netlist] --> SEED["seed_bugs.py<br/>plant one fault, record where"]
    SEED --> BAD[Damaged netlist]
    CLEAN --> A[Analyser]
    BAD --> A
    A --> DIFF["run_eval.py<br/>findings that are new in the damaged copy"]
    SEED -->|truth| DIFF
    DIFF --> SCORE["Recall, interval, warnings<br/>on clean boards"]
```

## How the parts talk to each other

Everything passes through two plain data types. `netlist.Design` holds components, pins and nets. `checks.Finding`
holds a rule name, severity, message and the affected parts and nets. A check is a function from a `Design` (and,
for physics checks, the solved voltages) to a list of findings. There is no shared state, database or service:
one process reads one file and writes one report.

## What happens on failure

| Failure | Behaviour |
|---|---|
| Netlist is malformed | `ValueError` naming the problem, nothing is reported |
| `kicad-cli` missing for a schematic | Clear error. A `.net` file still works without KiCad |
| Resistor value can't be read | Treated as 10k, so its net is biased rather than floating |
| Supply name carries no voltage (`VCC`) | 5 V assumed, and findings that depend on that are suppressed |
| Part not in `parts.json` | Limits are inferred from its supply pins. Datasheet-only checks are skipped |
| Net has no path to a supply | Reported as floating, not as 0 V |

Silence is the dangerous failure. A tool that reads no resistors still runs without an error, and this happened
(see `INTERVIEW_GUIDE.md`, problems met).

## Where the time goes

On the largest board (1,507 parts, about 3 s), four fifths of the time is spent parsing the netlist text. The checks take
0.6 s. The solver itself is cheap, because supplies split a board into small islands of resistors. The first
thing to try for a faster tool is a compiled S-expression parser.

## Trust boundary

The input is a text file from someone else. The parser builds lists and strings only: nothing in a netlist is
evaluated or run. The one external program, `kicad-cli`, is called with an argument list and no shell. With `--llm`,
the netlist is sent to Anthropic's API, so leave that off for confidential designs.
