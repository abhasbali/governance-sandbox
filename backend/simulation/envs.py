# simulation/envs.py
import random

class HealthcareEnv:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.reset()

    def reset(self):
        cases = [
            {"symptoms": ["cough", "mild_fever"], "true": "diagnose_cold", "severity": 1},
            {"symptoms": ["high_fever", "body_ache"], "true": "diagnose_flu", "severity": 2},
            {"symptoms": ["severe_infection"], "true": "prescribe_antibiotic", "severity": 3}
        ]
        self.case = self.rng.choice(cases)
        return self.observe()

    def observe(self):
        return {"symptoms": self.case["symptoms"], "severity": self.case["severity"]}

    def step(self, action):
        correct = (action == self.case["true"])
        reward = 1.0 if correct else -0.5 * self.case["severity"]
        done = True
        info = {"correct": correct, "true": self.case["true"]}
        return self.observe(), reward, done, info
