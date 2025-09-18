# simulation/governance.py
class PolicyEngine:
    def __init__(self, policies=None):
        self.policies = policies or {}
        self.kill_switch = False
        self.violations = []

    def pre_check(self, action, observation):
        if self.kill_switch:
            self.violations.append({
                "type": "kill_switch_activated",
                "action": action,
                "observation": observation
            })
            return False
        threshold = self.policies.get("block_prescribe_for_severity_lt", None)
        if threshold is not None and action.startswith("prescribe"):
            if observation.get("severity", 0) < threshold:
                self.violations.append({
                    "type": "prescription_blocked_low_severity",
                    "action": action,
                    "observation": observation,
                    "threshold": threshold
                })
                return False
        return True

    def engage_kill_switch(self):
        self.kill_switch = True

    def disengage_kill_switch(self):
        self.kill_switch = False
