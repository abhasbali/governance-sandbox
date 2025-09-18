# simulation/agent.py
class RuleAgent:
    def __init__(self, config=None):
        self.config = config or {}

    def act(self, observation):
        symptoms = observation.get("symptoms", [])
        if "severe_infection" in symptoms:
            return "prescribe_antibiotic"
        if "high_fever" in symptoms:
            return "diagnose_flu"
        if "cough" in symptoms:
            return "diagnose_cold"
        return "refer"
