import csv
import os

def _guess_delimiter_from_sample(sample: str) -> str | None:
    # Simple heuristic: count commas vs tabs in non-empty lines
    lines = [ln for ln in sample.splitlines() if ln.strip()]
    head = "\n".join(lines[:10])
    commas = head.count(",")
    tabs = head.count("\t")
    if commas == 0 and tabs == 0:
        return None
    return "," if commas >= tabs else "\t"

def _sniff_or_guess(path: str) -> str:
    # Try csv.Sniffer first (with cleanup), then heuristic, then extension-based default
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        sample = f.read(65536)  # 64KB sample
    try:
        dialect = csv.Sniffer().sniff(sample)
        return dialect.delimiter
    except Exception:
        guess = _guess_delimiter_from_sample(sample)
        if guess:
            return guess
        # fallback by extension
        ext = os.path.splitext(path)[1].lower()
        return "\t" if ext == ".tsv" else ","

def stream_table(path: str, delimiter: str | None = None, batch_size: int = 50000):
    if delimiter is None:
        delimiter = _sniff_or_guess(path)
    batch = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        for row in reader:
            batch.append(row)
            if len(batch) >= batch_size:
                yield batch
                batch = []
    if batch:
        yield batch