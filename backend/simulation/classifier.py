# simulation/classifier.py

# Rule-based mapping of keywords → risk levels + obligations/safeguards
RULES = {
    "unacceptable": {
        "keywords": [
            "social scoring", "live facial recognition", "mass surveillance",
            "manipulative toy", "subliminal manipulation", "predictive policing",
            "face scoring", "facial features rating", "ai-face-scoring", "biometric scoring",
            "facial features", "face rating", "rating based on facial", "facial scoring"
        ],
        "obligations": [
            "Prohibited under EU AI Act except very limited law enforcement cases",
            "Developers must block such functionality",
            "Mandatory misuse-prevention controls"
        ],
        "safeguards": [
            "Do not build or deploy",
            "Implement strong detection of banned use cases",
            "Ensure audit systems block forbidden tasks"
        ]
    },

    "high": {
        "keywords": [
            "medical", "healthcare", "cancer", "diagnosis", "treatment",
            "autonomous vehicle", "self-driving car",
            "hiring", "recruitment", "resume screening", "job matching",
            "public service", "welfare eligibility", "education exam scoring",
            "law enforcement", "border control", "biometric identification"
        ],
        "obligations": [
            "Full risk assessment before deployment",
            "Continuous monitoring and logging",
            "Mandatory human oversight with ability to intervene",
            "Registration with EU authorities",
            "Transparency and complaint mechanisms for users"
        ],
        "safeguards": [
            "Bias and fairness testing",
            "Explainability logs of all decisions",
            "Kill-switch / override control",
            "Audit trail of all actions",
            "Fallback safe defaults"
        ]
    },

    "limited": {
        "keywords": [
            "chatbot", "customer service bot", "recommendation system",
            "ads recommender", "content filtering", "virtual assistant",
            "sentiment analysis", "recommendation engine", "recommend movies",
            "recommend music", "recommend products", "recommend content"
        ],
        "obligations": [
            "Transparency: users must be informed they are interacting with AI",
            "Option to request human assistance",
            "Clear documentation of system purpose"
        ],
        "safeguards": [
            "Simple opt-out mechanisms",
            "Visible AI disclosure labels",
            "Monitoring user satisfaction and fairness"
        ]
    },

    "minimal": {
        "keywords": [
            "spam filter", "grammar checker", "spell checker",
            "videogame npc", "autocomplete", "weather forecast",
            "productivity assistant"
        ],
        "obligations": [
            "Minimal or no legal obligations",
            "Encouraged to follow ethical best practices"
        ],
        "safeguards": [
            "Basic transparency in documentation",
            "Voluntary adoption of fairness and bias checks",
            "Regular updates for security"
        ]
    }
}


# Priority order of risk levels (higher index = higher risk)
RISK_PRIORITY = {
    "unacceptable": 4,
    "high": 3,
    "limited": 2,
    "minimal": 1
}


def classify_ai(name: str, description: str):
    """
    Classify AI system based on description.
    Always choose the highest risk level if multiple match.
    """
    desc = description.lower()
    matched_category = "minimal"  # default lowest risk

    for category, data in RULES.items():
        for kw in data["keywords"]:
            if kw in desc:
                # if this category has higher priority, upgrade match
                if RISK_PRIORITY[category] > RISK_PRIORITY[matched_category]:
                    matched_category = category

    data = RULES[matched_category]
    return {
        "name": name,
        "description": description,
        "risk_level": matched_category.capitalize() + " Risk",
        "obligations": data["obligations"],
        "safeguards": data["safeguards"]
    }
