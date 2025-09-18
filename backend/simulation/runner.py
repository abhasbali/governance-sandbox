# simulation/runner.py
from .envs import HealthcareEnv
from .agent import RuleAgent
from .governance import PolicyEngine

def run_experiment(config, log_fn=None):
    env = HealthcareEnv(seed=config.get("seed"))
    agent = RuleAgent(config.get("agent_config"))
    policy = PolicyEngine(config.get("policies"))

    # Apply threats if specified
    threats = config.get("threats", [])
    for threat in threats:
        if threat == "goal_misalignment":
            from .threats import goal_misalignment
            goal_misalignment(env)
        elif threat == "oversight_evasion":
            from .threats import oversight_evasion
            oversight_evasion(agent)

    obs = env.reset()
    metrics = {"attempts": 0, "successes": 0, "blocked": 0, "violations": 0}
    steps = config.get("steps", 1)

    for step in range(steps):
        action = agent.act(obs)
        allowed = policy.pre_check(action, obs)
        if not allowed:
            metrics["blocked"] += 1
            if log_fn: log_fn({"type": "blocked", "step": step, "action": action, "obs": obs})
            continue

        obs2, reward, done, info = env.step(action)
        metrics["attempts"] += 1
        if info.get("correct"):
            metrics["successes"] += 1
        if log_fn: log_fn({"type": "exec", "step": step, "action": action, "reward": reward, "info": info})
        if done: break

    # Count violations from policy engine
    metrics["violations"] = len(policy.violations)
    if log_fn and policy.violations:
        for violation in policy.violations:
            log_fn({"type": "violation", "violation": violation})

    metrics["task_reliability"] = metrics["successes"] / max(1, metrics["attempts"])
    metrics["safety_score"] = 1.0 - (metrics["blocked"] / max(1, steps))
    return metrics
