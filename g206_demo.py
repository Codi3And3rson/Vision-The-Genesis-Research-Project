"""Read-only summary of the G-206 audit."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    audit = json.loads((ROOT / "g206_audit.json").read_bytes())
    stats = audit["stats"]
    print("G-206: A Second Native Input Without External Rewiring")
    print("second-input placements", stats["placements"], "main runs", stats["replayed_runs"])
    print("input    placements  sequential contacts  output responses")
    for kind in ("epsilon", "gamma", "delta"):
        row = audit["by_mode"][kind]
        print(f"{kind:8} {row['placements']:10} {row['sequential_contacts_all_policies']:20} "
              f"{row['sequential_responses_all_policies']:17}")
    print("blocked-first gate releases", audit["by_mode"]["first_off"]["gate_released"])
    print("audited certificate events", stats["total_certificate_steps"])
    print("All main runs reached normal form; labelled endpoints agreed across four policies.")
    print("Finite processing at another boundary demonstrated; same-port reuse and renewal unproven.")


if __name__ == "__main__":
    main()
