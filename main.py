from orchestrator.orchestrator import Orchestrator
from scenarios.scenario_2 import run_scenario_2
from scenarios.scenario_1 import run_scenario_1
from scenarios.scenario_4 import run_scenario_4

if __name__ == "__main__":
    orchestrator = Orchestrator({"1": run_scenario_1,"2": run_scenario_2,"4": run_scenario_4})
    orchestrator.start_orchestrator()

