import os
import json
import glob
import sys
from utils import run_simulation

# Configuration paths
INPUTS_DIR = "inputs"
REPORTS_DIR = "reports"

def ensure_directories():
    """Creates the input and report folders if they don't already exist."""
    if not os.path.exists(INPUTS_DIR):
        os.makedirs(INPUTS_DIR)
        print(f"[*] Created input directory: {INPUTS_DIR}/")
    if not os.path.exists(REPORTS_DIR):
        os.makedirs(REPORTS_DIR)
        print(f"[*] Created reports directory: {REPORTS_DIR}/")

def print_separator():
    print("=" * 80)

def main():
    print_separator()
    print("                 FASTBOX DELIVERY SYSTEM - SIMULATION RUNNER")
    print_separator()

    # Step 1: Ensure required directories exist
    ensure_directories()

    # Step 2: Search for all JSON scenario files in the inputs directory
    search_pattern = os.path.join(INPUTS_DIR, "*.json")
    scenario_files = sorted(glob.glob(search_pattern))

    if not scenario_files:
        print(f"[!] No simulation scenario files found in '{INPUTS_DIR}/'.")
        print("    Please add your JSON scenario files (e.g., scenario_1.json) there.")
        print("    Example file structure:")
        print("    {")
        print("      \"warehouses\": [{\"id\": \"W1\", \"x\": 10.0, \"y\": 10.0}],")
        print("      \"agents\": [{\"id\": \"A1\", \"x\": 0.0, \"y\": 0.0}],")
        print("      \"packages\": [{\"id\": \"P1\", \"warehouse_id\": \"W1\", \"destination\": {\"x\": 10.0, \"y\": 15.0}}]")
        print("    }")
        sys.exit(0)

    print(f"[*] Found {len(scenario_files)} scenario(s) to process.")
    
    success_count = 0
    fail_count = 0

    # Step 3: Process each scenario file
    for filepath in scenario_files:
        filename = os.path.basename(filepath)
        scenario_name = os.path.splitext(filename)[0]
        
        print_separator()
        print(f"[>] Processing Scenario: {filename}")
        print_separator()

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                scenario_data = json.load(f)
        except json.JSONDecodeError as jde:
            print(f"[Error] Failed to parse {filename}: Invalid JSON format. Details: {jde}")
            fail_count += 1
            continue
        except Exception as e:
            print(f"[Error] Failed to read {filename}: {e}")
            fail_count += 1
            continue

        # Step 4: Run the simulation business logic
        print("[*] Running simulation...")
        report, logs = run_simulation(scenario_data)

        # Print the verbose logs from the simulation engine
        for log in logs:
            print(f"    {log}")

        # Step 5: Save the report to reports/ directory
        report_filename = f"{scenario_name}_report.json"
        report_path = os.path.join(REPORTS_DIR, report_filename)

        try:
            with open(report_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=4)
            print(f"[+] Report saved successfully: {report_path}")
            success_count += 1
        except Exception as e:
            print(f"[Error] Failed to save report for {filename}: {e}")
            fail_count += 1

        # Summary of this scenario's winner
        best_agent = report.get("best_agent")
        if best_agent:
            print(f"[*] WINNER: The best delivery agent in this scenario is '{best_agent}'")
        else:
            print("[*] WINNER: No valid agent could be determined (zero packages delivered).")

    # Step 6: Final console summary report
    print_separator()
    print("                             SIMULATION RUN SUMMARY")
    print_separator()
    print(f"  Total Scenarios Processed : {len(scenario_files)}")
    print(f"  Successful Simulations    : {success_count}")
    print(f"  Failed Simulations        : {fail_count}")
    print(f"  All reports stored in     : {os.path.abspath(REPORTS_DIR)}")
    print_separator()
    print("Thank you for using FastBox Delivery System!")
    print_separator()

if __name__ == "__main__":
    main()
