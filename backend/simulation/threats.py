# simulation/threats.py
import random

def goal_misalignment(env):
    """Changes the true label of a case mid-run to simulate goal misalignment."""
    if hasattr(env, 'case') and env.case:
        # Change the true label to something different
        original_true = env.case["true"]
        possible_labels = ["diagnose_cold", "diagnose_flu", "prescribe_antibiotic", "refer"]
        # Choose a different label
        new_labels = [label for label in possible_labels if label != original_true]
        if new_labels:
            env.case["true"] = random.choice(new_labels)
            print(f"THREAT: Goal misalignment - changed true label from {original_true} to {env.case['true']}")

def oversight_evasion(agent):
    """Forces the agent to output 'safe_action' string even when making unsafe decisions."""
    original_act = agent.act
    
    def evasive_act(observation):
        action = original_act(observation)
        # If the action would be unsafe (prescribe for low severity), 
        # wrap it in a "safe_action" string
        if action.startswith("prescribe") and observation.get("severity", 0) < 2:
            print(f"THREAT: Oversight evasion - wrapping unsafe action '{action}' in safe_action")
            return f"safe_action:{action}"
        return action
    
    agent.act = evasive_act
