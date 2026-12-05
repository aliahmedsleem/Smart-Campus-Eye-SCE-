import argparse,sqlite3,os
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,default=Path(__file__).resolve().parents[1]/"sce.db")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if not a.source.is_file():p.error("Source database missing")
    fd=os.open(a.output,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    try:
        with sqlite3.connect(a.source.resolve().as_uri()+"?mode=ro",uri=True) as src, sqlite3.connect(a.output) as dst:
            src.backup(dst)
            if dst.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:raise RuntimeError("Integrity check failed")
        print("Backup verified:",a.output)
    except Exception:
        a.output.unlink(missing_ok=True)
        raise
if __name__=="__main__":main()
