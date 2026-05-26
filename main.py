import json
import math
import os
import csv

# ---------------------------------------------------
# Function to calculate Euclidean distance
# ---------------------------------------------------
def calculate_distance(point1, point2):
    return math.sqrt(
        (point2[0] - point1[0]) ** 2 +
        (point2[1] - point1[1]) ** 2
    )


# ---------------------------------------------------
# Function to load JSON data
# ---------------------------------------------------
def load_json(file_path):
    with open(file_path, "r") as file:
        data = json.load(file)
    return data


# ---------------------------------------------------
# Function to create warehouse lookup dictionary
# Supports BOTH list and dictionary JSON formats
# ---------------------------------------------------
def get_warehouse_locations(warehouses):

    warehouse_dict = {}

    # Case 1: warehouses is already a dictionary
    if isinstance(warehouses, dict):

        return warehouses

    # Case 2: warehouses is a list
    elif isinstance(warehouses, list):

        for warehouse in warehouses:

            warehouse_dict[warehouse["id"]] = (
                warehouse["location"]
            )

    return warehouse_dict


# ---------------------------------------------------
# Function to create agent lookup dictionary
# Supports BOTH list and dictionary JSON formats
# ---------------------------------------------------
def get_agent_locations(agents):

    agent_dict = {}

    # Case 1: agents already dictionary
    if isinstance(agents, dict):

        return agents

    # Case 2: agents list
    elif isinstance(agents, list):

        for agent in agents:

            agent_dict[agent["id"]] = (
                agent["location"]
            )

    return agent_dict


# ---------------------------------------------------
# Function to find nearest agent
# ---------------------------------------------------
def find_nearest_agent(warehouse_location, agents):

    nearest_agent = None
    minimum_distance = float("inf")

    for agent_id, agent_location in agents.items():

        distance = calculate_distance(agent_location, warehouse_location)

        if distance < minimum_distance:
            minimum_distance = distance
            nearest_agent = agent_id

    return nearest_agent, minimum_distance


# ---------------------------------------------------
# Main simulation function
# ---------------------------------------------------
def simulate_delivery(data):

    warehouses = get_warehouse_locations(data["warehouses"])
    agents = get_agent_locations(data["agents"])
    packages = data["packages"]

    report = {}

    # Initialize report
    for agent_id in agents.keys():
        report[agent_id] = {
            "packages_delivered": 0,
            "total_distance": 0
        }

    # Process each package
    for package in packages:

        warehouse_id = package.get(
    "warehouse_id",
    package.get("warehouse")
)
        warehouse_location = warehouses[warehouse_id]
        destination = package["destination"]

        # Find nearest agent
        nearest_agent, agent_to_warehouse_distance = find_nearest_agent(
            warehouse_location,
            agents
        )

        # Warehouse to destination distance
        warehouse_to_destination_distance = calculate_distance(
            warehouse_location,
            destination
        )

        # Total delivery distance
        total_delivery_distance = (
            agent_to_warehouse_distance +
            warehouse_to_destination_distance
        )

        # Update report
        report[nearest_agent]["packages_delivered"] += 1

        report[nearest_agent]["total_distance"] += (
            total_delivery_distance
        )

    # Calculate efficiency
    best_agent = None
    best_efficiency = float("inf")

    for agent_id in report.keys():

        packages_delivered = report[agent_id]["packages_delivered"]

        if packages_delivered > 0:

            total_distance = report[agent_id]["total_distance"]

            efficiency = (
                total_distance / packages_delivered
            )

            report[agent_id]["total_distance"] = round(
                total_distance,
                2
            )

            report[agent_id]["efficiency"] = round(
                efficiency,
                2
            )

            if efficiency < best_efficiency:
                best_efficiency = efficiency
                best_agent = agent_id

        else:
            report[agent_id]["efficiency"] = 0

    report["best_agent"] = best_agent

    return report


# ---------------------------------------------------
# Function to save report
# ---------------------------------------------------
def save_report(report, output_path):

    with open(output_path, "w") as file:
        json.dump(report, file, indent=4)

    print(f"Report saved to: {output_path}")

# ---------------------------------------------------
# Function to export best agent to CSV
# ---------------------------------------------------
def export_best_agent_to_csv(report, csv_path):

    best_agent = report["best_agent"]

    if best_agent is None:
        return

    agent_data = report[best_agent]

    with open(csv_path, "w", newline="") as file:

        writer = csv.writer(file)

        # Header
        writer.writerow([
            "Agent",
            "Packages Delivered",
            "Total Distance",
            "Efficiency"
        ])

        # Data
        writer.writerow([
            best_agent,
            agent_data["packages_delivered"],
            agent_data["total_distance"],
            agent_data["efficiency"]
        ])

    print(f"CSV saved to: {csv_path}")

# ---------------------------------------------------
# Process all test cases
# ---------------------------------------------------
def process_test_cases():

    test_case_folder = "test_cases"
    output_folder = "outputs"

    files = os.listdir(test_case_folder)

    for file_name in files:

        if file_name.endswith(".json"):

            file_path = os.path.join(
                test_case_folder,
                file_name
            )

            print(f"\nProcessing: {file_name}")

            data = load_json(file_path)

            report = simulate_delivery(data)

            output_file_name = (
                file_name.replace(".json", "_report.json")
            )

            output_path = os.path.join(
                output_folder,
                output_file_name
            )

            # Save JSON report
            save_report(report, output_path)

            # ---------------------------------------------------
            # CSV export for best agent
            # ---------------------------------------------------
            csv_file_name = (
                file_name.replace(
                    ".json",
                    "_best_agent.csv"
                )
            )

            csv_path = os.path.join(
                "csv_reports",
                csv_file_name
            )

            export_best_agent_to_csv(
                report,
                csv_path
            )

            print(json.dumps(report, indent=4))

# ---------------------------------------------------
# Main execution
# ---------------------------------------------------
if __name__ == "__main__":

    process_test_cases()
