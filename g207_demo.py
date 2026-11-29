"""Read-only G-207 result summary."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    a = json.loads((ROOT / "g207_audit.json").read_bytes())
    print("G-207: Exact Same-Interface Restoration and Reuse")
    print("template     contexts   runs   restored before second   reuse")
    for stage in ("raw", "normalized"):
        r = a["by_stage"][stage]
        print(f"{stage:12} {r['contexts']:8} {r['runs']:6} {r['restoration_snapshot_runs']:24} {r['same_interface_reuse_runs']:7}")
    print("separate loop control: selected-use successes", a["loop_controls"]["same_interface_reuse_runs"],
          "causally ready successes", a["loop_controls"]["causally_ready_reuse_runs"])
    print("audited certificate events", a["stats"]["total_certificate_steps"])
    print("No sampled motif restored its exact interface in this screen.")
    print("The known loop control renews its core under selected schedules; readiness is not protected.")


if __name__ == "__main__":
    main()
