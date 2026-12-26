"""Jalankan sembilan notebook atau audit hasil tersimpan tanpa training."""
import argparse
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
os.environ.update(MPLBACKEND="Agg", PYTHONUTF8="1", OPENBLAS_NUM_THREADS="1",
                  PATH=str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"])


def run(only_last=False):
    import nbformat
    from nbclient import NotebookClient
    paths = sorted((ROOT / "notebooks").glob("[0-9][0-9]_*.ipynb"))
    assert [p.name[:2] for p in paths] == [f"{i:02}" for i in range(1, 10)]
    (ROOT/"models/final_model").mkdir(parents=True,exist_ok=True)
    log=ROOT/"reproducibility/eksekusi.txt"
    if not only_last:
        log.write_text("")
    for path in (paths[-1:] if only_last else paths):
        start = time.perf_counter()
        print("Mulai", path.name, flush=True)
        nb = nbformat.read(path, as_version=4)
        for cell in nb.cells:
            if cell.cell_type=="code":
                cell.outputs=[]
                cell.execution_count=None
        client = NotebookClient(nb, kernel_name="python3", timeout=1200, record_timing=False,
                                resources={"metadata": {"path": str(path.parent)}})
        client.execute()
        nbformat.validate(nb)
        nbformat.write(nb, path)
        msg=f"{path.name} | OK | {time.perf_counter()-start:.1f} s"
        print(msg, flush=True)
        with log.open("a") as f:
            print(msg, file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Cek CSV dan model tanpa melatih")
    parser.add_argument("--last",action="store_true",help="Ulangi notebook 09 dari hasil 01–08")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Jalankan tanpa -O.")
    start = time.perf_counter()
    if not args.verify:
        run(args.last)
    from verify import audit
    audit()
    if not args.verify:
        import runpy
        runpy.run_path(str(ROOT/"reproducibility/demo.py"))
    print(f"Total {time.perf_counter()-start:.1f} detik")
