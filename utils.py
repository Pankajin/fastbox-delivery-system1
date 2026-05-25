import math

def calculate_euclidean_distance(coord1, coord2):
    """
    Calculates the Euclidean distance between two 2D coordinates.
    
    Supports:
      - Dictionary coordinate format: {"x": float, "y": float}
      - Sequence coordinate format: (x, y) or [x, y]
      
    Args:
        coord1 (dict/tuple/list): Starting point coordinates.
        coord2 (dict/tuple/list): Ending point coordinates.
        
    Returns:
        float: The calculated Euclidean distance.
    """
    # Parse coord1 safely
    if coord1 is None:
        x1, y1 = 0.0, 0.0
    elif isinstance(coord1, dict):
        x1 = float(coord1.get('x', 0.0))
        y1 = float(coord1.get('y', 0.0))
    elif isinstance(coord1, (list, tuple)) and len(coord1) >= 2:
        x1, y1 = float(coord1[0]), float(coord1[1])
    else:
        x1, y1 = 0.0, 0.0
        
    # Parse coord2 safely
    if coord2 is None:
        x2, y2 = 0.0, 0.0
    elif isinstance(coord2, dict):
        x2 = float(coord2.get('x', 0.0))
        y2 = float(coord2.get('y', 0.0))
    elif isinstance(coord2, (list, tuple)) and len(coord2) >= 2:
        x2, y2 = float(coord2[0]), float(coord2[1])
    else:
        x2, y2 = 0.0, 0.0

    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


class Agent:
    """
    Represents a delivery agent in the logistics system.
    Tracks location, total distance covered, and packages delivered.
    """
    def __init__(self, agent_id, x, y):
        self.id = str(agent_id)
        self.x = float(x)
        self.y = float(y)
        self.total_distance = 0.0
        self.packages_delivered = 0

    def get_coordinates(self):
        """Returns current coordinates of the agent."""
        return {"x": self.x, "y": self.y}

    def deliver(self, warehouse_coord, destination_coord):
        """
        Simulates the travel sequence: Agent -> Warehouse -> Package Destination.
        Updates agent position, total distance, and packages delivered.
        
        Args:
            warehouse_coord (dict/tuple/list): Location of the source warehouse.
            destination_coord (dict/tuple/list): Location of the package destination.
            
        Returns:
            tuple: (distance_to_warehouse, distance_to_destination)
        """
        # Distance from agent's current position to the warehouse
        dist_to_warehouse = calculate_euclidean_distance(self.get_coordinates(), warehouse_coord)
        
        # Distance from the warehouse to the package's destination
        dist_to_destination = calculate_euclidean_distance(warehouse_coord, destination_coord)
        
        trip_distance = dist_to_warehouse + dist_to_destination
        
        # Update agent stats
        self.total_distance += trip_distance
        self.packages_delivered += 1
        
        # Update agent's current position to the package's destination coordinate safely
        if isinstance(destination_coord, dict):
            self.x = float(destination_coord.get('x', 0.0))
            self.y = float(destination_coord.get('y', 0.0))
        elif isinstance(destination_coord, (list, tuple)) and len(destination_coord) >= 2:
            self.x = float(destination_coord[0])
            self.y = float(destination_coord[1])
            
        return dist_to_warehouse, dist_to_destination


def run_simulation(scenario_data):
    """
    Runs the delivery simulation on a scenario and generates a summary report.
    
    Simulation flow:
      1. Parses warehouses and agents.
      2. Iterates over packages in sequence.
      3. Assigns each package to the nearest available agent based on agent to warehouse distance.
      4. Moves the agent: agent -> warehouse -> destination.
      5. Calculates total distance, count of packages, and efficiency for each agent.
      6. Selects the overall best agent (minimum efficiency, tie-break by package count, alphabetical ID).
      
    Args:
        scenario_data (dict): Dictionary parsed from a scenario JSON file.
        
    Returns:
        tuple: (report_dict, logs_list)
    """
    logs = []
    
    # 1. Parse warehouses
    warehouses_dict = {}
    warehouses_list = scenario_data.get("warehouses", [])
    for w in warehouses_list:
        w_id = w.get("id")
        if w_id is not None:
            warehouses_dict[w_id] = w

    # 2. Parse agents
    agents_list = scenario_data.get("agents", [])
    agents = []
    for a in agents_list:
        a_id = a.get("id")
        x = a.get("x")
        y = a.get("y")
        if a_id is not None and x is not None and y is not None:
            agents.append(Agent(a_id, x, y))
        else:
            logs.append(f"Warning: Invalid agent data found and skipped: {a}")

    if not agents:
        logs.append("Error: No valid agents found in the scenario.")
        return {"best_agent": None}, logs

    agent_by_id = {agent.id: agent for agent in agents}

    # 3. Simulate package deliveries in sequence
    packages_list = scenario_data.get("packages", [])
    packages_processed = 0

    for pkg in packages_list:
        pkg_id = pkg.get("id")
        w_id = pkg.get("warehouse_id")
        dest = pkg.get("destination")

        if not pkg_id or not dest:
            logs.append(f"Warning: Invalid package data skipped: {pkg}")
            continue

        # Retrieve warehouse source coordinates safely
        warehouse_coord = None
        if w_id and w_id in warehouses_dict:
            w_data = warehouses_dict[w_id]
            if isinstance(w_data, dict):
                if "x" in w_data and "y" in w_data:
                    warehouse_coord = {"x": w_data.get("x"), "y": w_data.get("y")}
                elif "location" in w_data:
                    loc = w_data["location"]
                    if isinstance(loc, dict):
                        warehouse_coord = {"x": loc.get("x"), "y": loc.get("y")}
                    elif isinstance(loc, (list, tuple)) and len(loc) >= 2:
                        warehouse_coord = {"x": loc[0], "y": loc[1]}
        elif "warehouse_source" in pkg:
            warehouse_coord = pkg["warehouse_source"]
        
        # Verify coordinates resolved successfully
        if warehouse_coord is None:
            logs.append(f"Warning: Package {pkg_id} skipped because warehouse coordinates could not be resolved.")
            continue
            
        # Parse destination coordinates safely
        if isinstance(dest, dict):
            dest_x = float(dest.get("x", 0.0))
            dest_y = float(dest.get("y", 0.0))
        elif isinstance(dest, (list, tuple)) and len(dest) >= 2:
            dest_x = float(dest[0])
            dest_y = float(dest[1])
        else:
            logs.append(f"Warning: Package {pkg_id} skipped because destination coordinates are invalid.")
            continue

        # Find the nearest agent to the warehouse
        nearest_agent = None
        min_dist = float('inf')

        for agent in agents:
            dist = calculate_euclidean_distance(agent.get_coordinates(), warehouse_coord)
            if dist < min_dist:
                min_dist = dist
                nearest_agent = agent
            elif math.isclose(dist, min_dist, rel_tol=1e-9):
                # Tie-breaker: choose alphabetically smaller agent ID
                if nearest_agent is None or agent.id < nearest_agent.id:
                    nearest_agent = agent

        if nearest_agent is None:
            logs.append(f"Warning: No agent available to deliver package {pkg_id}.")
            continue

        # Track location before starting trip for clear logging
        start_x, start_y = nearest_agent.x, nearest_agent.y

        # Deliver package and update agent state
        dist_to_w, dist_to_d = nearest_agent.deliver(warehouse_coord, dest)
        total_trip = dist_to_w + dist_to_d
        packages_processed += 1

        w_x = warehouse_coord.get("x") if isinstance(warehouse_coord, dict) else warehouse_coord[0]
        w_y = warehouse_coord.get("y") if isinstance(warehouse_coord, dict) else warehouse_coord[1]

        logs.append(
            f"Package {pkg_id}: Assigned to Agent {nearest_agent.id}. "
            f"Trip: Agent({start_x:.1f}, {start_y:.1f}) -> "
            f"Warehouse {w_id or 'unknown'}({w_x:.1f}, {w_y:.1f}) [dist: {dist_to_w:.2f}] -> "
            f"Destination({dest_x:.1f}, {dest_y:.1f}) [dist: {dist_to_d:.2f}]. "
            f"Trip distance: {total_trip:.2f}. Agent cumulative distance: {nearest_agent.total_distance:.2f}."
        )

    # 4. Generate summary reports and identify the best agent
    agent_reports = {}
    best_agent_id = None
    min_efficiency = float('inf')
    best_agent_packages = -1

    # Process agents in alphabetical order for stable output structures
    for agent_id in sorted(agent_by_id.keys()):
        agent = agent_by_id[agent_id]
        if agent.packages_delivered > 0:
            # Round values to 2 decimal places as per report guidelines
            total_dist_rounded = round(agent.total_distance, 2)
            efficiency_rounded = round(agent.total_distance / agent.packages_delivered, 2)
            
            agent_reports[agent_id] = {
                "packages_delivered": agent.packages_delivered,
                "total_distance": total_dist_rounded,
                "efficiency": efficiency_rounded
            }

            # Best Agent selection logic
            # Lower efficiency = better agent
            if efficiency_rounded < min_efficiency:
                min_efficiency = efficiency_rounded
                best_agent_id = agent_id
                best_agent_packages = agent.packages_delivered
            elif math.isclose(efficiency_rounded, min_efficiency, rel_tol=1e-9):
                # Tie-breaker 1: Choose the agent with more packages delivered
                if agent.packages_delivered > best_agent_packages:
                    best_agent_id = agent_id
                    best_agent_packages = agent.packages_delivered
                # Tie-breaker 2: Alphabetically smaller agent ID
                elif agent.packages_delivered == best_agent_packages:
                    if best_agent_id is None or agent_id < best_agent_id:
                        best_agent_id = agent_id
        else:
            # Handle zero delivery case safely to prevent DivisionByZero
            agent_reports[agent_id] = {
                "packages_delivered": 0,
                "total_distance": 0.0,
                "efficiency": 0.0
            }

    # Format the report output
    report = agent_reports
    report["best_agent"] = best_agent_id

    logs.append(f"Simulation ended. Total packages delivered: {packages_processed}. Winner: {best_agent_id}.")
    return report, logs
