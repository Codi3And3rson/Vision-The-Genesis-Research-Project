"""Read-only summary of the audited G-205 evidence."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    audit = json.loads((ROOT / "g205_audit.json").read_text(encoding="utf-8"))
    stats = audit["stats"]
    print("G-205: Active Interface Contracts and Finite Native Composition")
    print("occurrences", stats["occurrences"], "motifs", stats["motifs"],
          "boundary labels", stats["boundary_labels"])
    print("input     trials  consumed  distal response  routed pairs")
    for kind in ("epsilon", "gamma", "delta"):
        row = audit["by_kind"][kind]
        print(f"{kind:8} {row['trials']:7} {row['inputs_consumed']:9} "
              f"{row['changed_spectator_cases']:16} {row['label_pairs']:13}")
    print("native consumer comparisons", audit["consumers"]["comparisons"],
          "input-required", audit["consumers"]["input_required"])
    routing = audit["routing"]
    print("payload routes", routing["selected_pairs"], "exact deliveries across all policies",
          routing["original_payload_delivered_all_policies"], "runs", routing["runs"])
    print("finite controls", audit["controls"]["cases"], "steps", audit["controls"]["steps"])
    print("total audited rewrite events", stats["total_replayed_steps"])
    print("No reusable module cycle or autonomous reproductive closure demonstrated.")


if __name__ == "__main__":
    main()
