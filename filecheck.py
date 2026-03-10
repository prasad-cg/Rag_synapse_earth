import sys, csv, os

def detect(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        sample = f.read(65536)
    try:
        dialect = csv.Sniffer().sniff(sample)
        delim = dialect.delimiter
        src = "csv.Sniffer"
    except Exception:
        lines = [ln for ln in sample.splitlines() if ln.strip()]
        head = "\n".join(lines[:10])
        commas = head.count(",")
        tabs = head.count("\t")
        if commas == 0 and tabs == 0:
            ext = os.path.splitext(path)[1].lower()
            delim = "\t" if ext == ".tsv" else ","
            src = f"fallback by extension ({ext})"
        else:
            delim = "," if commas >= tabs else "\t"
            src = "heuristic (counts)"
    return delim, src

def preview(path, delimiter, n=3):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        print("Header fields:", reader.fieldnames)
        for i, row in enumerate(reader):
            if i >= n: break
            print(f"Row {i+1}:", {k: row[k] for k in reader.fieldnames[:5]})

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/filecheck.py <path-to-file>")
        sys.exit(1)
    p = sys.argv[1]
    delim, src = detect(p)
    print(f"Detected delimiter = {repr(delim)} via {src}")
    preview(p, delim)