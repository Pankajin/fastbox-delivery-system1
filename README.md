# FastBox Delivery System

A clean, modular, and production-ready logistics simulation system written in pure Python. The system processes batch delivery simulation scenarios, maps packages to the nearest agent, simulates the dynamic trips of agents (Agent &rarr; Warehouse &rarr; Destination), tracks performance metrics, and automatically generates audit-ready JSON reports.

---

## Folder Structure

```
fastbox-delivery-system/
├── inputs/                  # Folder containing JSON input scenarios
│   ├── scenario_1.json      # Standard test scenario
│   └── scenario_2.json      # Edge case scenario (testing zero delivery safety)
├── reports/                 # Folder where generated JSON simulation reports are saved
│   ├── scenario_1_report.json
│   └── scenario_2_report.json
├── utils.py                 # Core simulation engine and agent matching algorithms
├── main.py                  # CLI Orchestrator (scans inputs, runs simulation, writes reports)
├── requirements.txt         # Explains dependency architecture (Standard Library only)
└── README.md                # System documentation, design decisions, and complexity analysis
```

---

## Design & Simulation Logic

The **FastBox Delivery System** is designed using a dynamic simulation model:

1. **Euclidean Coordinates**: All locations (agents, warehouses, package destinations) are mapped on a 2D Cartesian plane. Distances are calculated using the Euclidean distance formula:
   $$d = \sqrt{(x_1 - x_2)^2 + (y_1 - y_2)^2}$$

2. **Sequential Queue Assignment**: Packages are processed in the exact sequential order they are listed in the input scenario file.

3. **Nearest Agent Matching**: For each package, the system evaluates the distance from each agent's **current position** to the package's starting warehouse. The agent closest to that warehouse is assigned the package.

4. **Dynamic Routing & Movement**: 
   - Once assigned, the agent travels from their current coordinates to the source warehouse, and then to the package's destination coordinates.
   - The agent's coordinates are **dynamically updated** to the package destination upon completing the delivery.
   - For subsequent packages, the agent's new position is used for matching.

5. **Efficiency Metric**:
   - An agent's efficiency is calculated as:
     $$\text{Efficiency} = \frac{\text{Total Distance}}{\text{Packages Delivered}}$$
   - A **lower** efficiency value represents a better-performing agent (less distance traveled per package delivered).

---

## Core Assumptions

- **Linear Trips**: Agents travel along a straight coordinate path between two points. Physical road obstructions, traffic, and speed variables are out of scope for this simulation.
- **Dynamic Updates**: Agents move sequentially. If an agent is assigned Package A and then Package B, the agent will deliver Package A (updating their position to the destination of A) before their distance to the warehouse of Package B is evaluated. This accurately models real-world courier progression.
- **Zero Package Deliveries**: If an agent never gets assigned a package (e.g., they are located too far away compared to others), their efficiency is marked as `0.0` or left uncalculated. They are automatically disqualified from being the `best_agent` to prevent division-by-zero errors.
- **Tie-Breaker Strategy**:
  - **Nearest Agent Matching**: If two agents are exactly the same distance from a warehouse, the agent with the alphabetically smaller ID is selected.
  - **Best Agent Selection**: If two agents have the same rounded efficiency:
    1. The agent who delivered **more packages** is selected.
    2. If package counts are also equal, the agent with the **alphabetically smaller ID** is selected.

---

## Complexity Analysis

Let $A$ be the number of agents, $W$ be the number of warehouses, and $P$ be the number of packages in a scenario.

### Time Complexity: $O(W + A \log A + P \times A)$
1. **Scenario Loading & Parsing**: 
   - Warehouses are loaded into a hashtable lookup: $O(W)$ time.
   - Agents are parsed and instantiated: $O(A)$ time.
2. **Simulation loop**: 
   - For each of the $P$ packages, we perform a linear search across $A$ agents to find the nearest one: $O(P \times A)$ time.
   - Updating agent positions and distance accumulators takes $O(1)$ time per package.
3. **Report Compilation & Best Agent Search**:
   - Sorting all agent IDs alphabetically to guarantee a stable JSON structure: $O(A \log A)$ time.
   - Finding the best agent takes a single linear pass over the results: $O(A)$ time.

### Space Complexity: $O(W + A + P)$
- The system stores $W$ warehouses, $A$ agents, and $P$ packages in memory during the execution.
- Output dictionaries and stdout logs scale linearly with the number of agents and simulation steps, keeping the memory foot-print extremely lightweight.

---

## How to Run the Simulation

### Prerequisites
- **Python 3.6+** installed on your system.
- No external packages or pip installations are required.

### Setup and Running
1. Open a terminal or Command Prompt in the project folder `fastbox-delivery-system/`.
2. Add your custom simulation JSON files inside the `inputs/` folder (standard templates `scenario_1.json` and `scenario_2.json` are already provided).
3. Execute the simulation runner:
   ```bash
   python main.py
   ```
4. Check the terminal console for a rich, human-readable step-by-step audit trail.
5. Inspect the generated report files in the `reports/` folder.

### Sample Report Format
```json
{
    "A1": {
        "packages_delivered": 2,
        "total_distance": 85.32,
        "efficiency": 42.66
    },
    "best_agent": "A1"
}
```
