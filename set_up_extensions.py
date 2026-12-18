"""Record the student's first manual Section 3 run. Does not fit the baseline."""
import json
from robustness import SETTINGS, READINGS, PLACEBOS, settings


def main():
    print("Use only your own completed manual Section 3 work from the Hansen starter.")
    print("The settings file is for the repository. Do not paste private information.")
    column = input("Original score field used in that run (bac1, bac2 or low_score): ").strip()
    if column not in READINGS:
        raise SystemExit("Unknown source field. Nothing was saved.")
    print("Supported adjustment fields:", ", ".join([*PLACEBOS, "year"]))
    controls = input("Your control field names, comma-separated. Blank means none: ")
    controls = [item.strip() for item in controls.split(",") if item.strip()]
    if not set(controls) <= set(PLACEBOS) | {"year"} or len(controls) != len(set(controls)):
        raise SystemExit("Check for unrecognized or duplicate controls. Nothing was saved.")
    command = input("Your first manual Section 3 command, on one line: ").strip()
    observed = input("What did the command print? Include units: ").strip()
    if not command or not observed:
        raise SystemExit("Complete a manual check first. Nothing was saved.")
    obj = dict(running=column, controls=controls, manual_section3_command=command,
               manual_section3_observation=observed)
    SETTINGS.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf8")
    assert settings() == obj
    print("Saved settings.json. Review the settings before committing them.")


if __name__ == "__main__":
    main()
