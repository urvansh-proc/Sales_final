"""National / territory summaries and QC checks built from the job output."""

import re

import pandas as pd

_SKIP_WORDS = ("zip", "code", "npi", "flag", "week", "year", "quarter", "month", "date", "split", "rank")


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def detect_columns(df: pd.DataFrame) -> dict:
    """Best-effort guess of the product / territory / measure columns."""
    cols = list(df.columns)
    norm = {c: _norm(c) for c in cols}

    def pick(word, prefer=()):
        hits = [c for c in cols if word in norm[c]]
        for p in prefer:
            for c in hits:
                if p in norm[c]:
                    return c
        return hits[0] if hits else None

    measures = [
        c for c in cols
        if pd.api.types.is_numeric_dtype(df[c])
        and not any(w in norm[c] for w in _SKIP_WORDS)
        and not norm[c].endswith("id")
    ]
    return {
        "product": pick("product", prefer=("name",)),
        "territory": pick("territory", prefer=("name", "code")),
        "measures": measures[:6],
    }


def _summary(df: pd.DataFrame, key: str, measures: list) -> pd.DataFrame:
    out = df.groupby(key, dropna=False).agg(**{"Rows": (key, "size")}, **{m: (m, "sum") for m in measures})
    out = out.reset_index().sort_values(measures[0] if measures else "Rows", ascending=False)
    return out


def product_summary(df: pd.DataFrame):
    d = detect_columns(df)
    return None if not d["product"] else _summary(df, d["product"], d["measures"])


def territory_summary(df: pd.DataFrame):
    d = detect_columns(df)
    return None if not d["territory"] else _summary(df, d["territory"], d["measures"])


def run_checks(output, config, files, mapping, required_files, required_columns, last_run):
    """List of {status: pass|review|fail|info, title, detail}."""
    checks = []

    def add(status, title, detail):
        checks.append({"status": status, "title": title, "detail": detail})

    # Run status
    if last_run is None:
        add("info", "Latest job run", "No run information available.")
    elif last_run["running"]:
        add("review", "Latest job run", "A run is still in progress.")
    elif "Success" in last_run["status"] or "succe" in last_run["status"].lower():
        add("pass", "Latest job run", f"Run {last_run['run_id']} finished successfully.")
    else:
        add("fail", "Latest job run", f"Run {last_run['run_id']} ended with: {last_run['status']}.")

    # Inputs
    missing = [f["display_name"] for f in required_files if not files.get(f["id"], {}).get("path")]
    add("pass" if not missing else "fail", "Input files",
        "All required files are uploaded." if not missing else "Missing: " + ", ".join(missing))

    unmapped = []
    for fid, spec in required_columns.items():
        m = mapping.get(fid, {})
        gaps = [c for c in spec["required_columns"] if not m.get(c)]
        if gaps:
            unmapped.append(f"{spec['display_name']} ({len(gaps)})")
    add("pass" if not unmapped else "fail", "Column mapping",
        "Every required column is mapped." if not unmapped else "Unmapped columns in: " + ", ".join(unmapped))

    total = int(config["open_split"]) + int(config["closed_split"])
    add("pass" if total == 100 else "fail", "Credit allocation",
        f"Open {config['open_split']}% + closed {config['closed_split']}% = {total}%.")

    # Output
    if output is None:
        add("fail", "Output available", "No output found in output/latest/.")
        return checks

    df = output["df"]
    add("pass" if len(df) else "fail", "Output available", f"{len(df):,} rows, {df.shape[1]} columns.")

    dupes = int(df.duplicated().sum())
    add("pass" if dupes == 0 else "review", "Duplicate rows",
        "No duplicate rows." if dupes == 0 else f"{dupes:,} fully duplicated rows found.")

    d = detect_columns(df)
    for label, col in (("Product", d["product"]), ("Territory", d["territory"])):
        if col:
            n = int(df[col].isna().sum())
            add("pass" if n == 0 else "review", f"{label} coverage",
                f"No blank values in '{col}'." if n == 0 else f"{n:,} rows have a blank '{col}'.")
        else:
            add("info", f"{label} coverage", f"No {label.lower()} column detected in the output.")

    neg = {m: int((df[m] < 0).sum()) for m in d["measures"] if (df[m] < 0).any()}
    add("pass" if not neg else "review", "Negative values",
        "No negative values in numeric columns." if not neg
        else "; ".join(f"'{k}': {v:,} rows" for k, v in neg.items()))

    plpd = files.get("plpd", {}).get("rows")
    if plpd:
        add("info", "Output vs PLPD rows", f"{len(df):,} output rows from {int(plpd):,} PLPD input rows.")
    return checks
