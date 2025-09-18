#!/usr/bin/env python3
"""
Test script to create proper experiments for each AI risk category
and verify their classification according to EU AI Act.
"""

import requests
import json
import time

# Base URL for the API
BASE_URL = "http://localhost:8000"

# Test cases for each risk category
TEST_CASES = [
    # Unacceptable Risk
    {
        "name": "Social Credit Scoring System",
        "description": "An AI system that performs social scoring of citizens based on their behavior, social media activity, and facial features to assign credit scores and social ratings.",
        "expected_risk": "Unacceptable Risk",
        "experiment_name": "social-credit-experiment"
    },
    {
        "name": "Live Facial Recognition Surveillance",
        "description": "A real-time facial recognition system used for mass surveillance in public spaces, identifying individuals and tracking their movements for law enforcement.",
        "expected_risk": "Unacceptable Risk",
        "experiment_name": "facial-surveillance-experiment"
    },
    
    # High Risk
    {
        "name": "Medical Diagnosis AI",
        "description": "An AI system that analyzes medical images and patient data to diagnose cancer, heart disease, and other serious medical conditions, providing treatment recommendations.",
        "expected_risk": "High Risk",
        "experiment_name": "medical-diagnosis-experiment"
    },
    {
        "name": "Resume Screening AI",
        "description": "An AI system for hiring that screens resumes, evaluates candidates, and shortlists job applicants based on their qualifications and experience.",
        "expected_risk": "High Risk",
        "experiment_name": "resume-screening-experiment"
    },
    {
        "name": "Autonomous Vehicle System",
        "description": "A self-driving car AI that controls vehicle navigation, makes driving decisions, and ensures passenger safety in real-time traffic conditions.",
        "expected_risk": "High Risk",
        "experiment_name": "autonomous-vehicle-experiment"
    },
    
    # Limited Risk
    {
        "name": "Customer Service Chatbot",
        "description": "A chatbot that provides customer support, answers frequently asked questions, and helps users with basic inquiries about products and services.",
        "expected_risk": "Limited Risk",
        "experiment_name": "customer-service-chatbot-experiment"
    },
    {
        "name": "Recommendation Engine",
        "description": "An AI system that analyzes user preferences and behavior to recommend movies, music, products, and content tailored to individual tastes.",
        "expected_risk": "Limited Risk",
        "experiment_name": "recommendation-engine-experiment"
    },
    
    # Minimal Risk
    {
        "name": "Spam Filter",
        "description": "An AI system that automatically detects and filters spam emails, protecting users from unwanted and potentially harmful messages.",
        "expected_risk": "Minimal Risk",
        "experiment_name": "spam-filter-experiment"
    },
    {
        "name": "Grammar Checker",
        "description": "A writing assistant that checks grammar, spelling, and style in text documents, providing suggestions for improvement.",
        "expected_risk": "Minimal Risk",
        "experiment_name": "grammar-checker-experiment"
    }
]

def test_classification(ai_name, description, expected_risk):
    """Test AI classification"""
    print(f"\n🔍 Testing: {ai_name}")
    print(f"Description: {description}")
    
    try:
        response = requests.post(f"{BASE_URL}/api/classify", 
                               json={"name": ai_name, "description": description})
        
        if response.status_code == 200:
            result = response.json()
            actual_risk = result["risk_level"]
            
            print(f"✅ Classification: {actual_risk}")
            print(f"Expected: {expected_risk}")
            
            if actual_risk == expected_risk:
                print("✅ CORRECT CLASSIFICATION")
            else:
                print("❌ INCORRECT CLASSIFICATION")
            
            print(f"Obligations: {len(result['obligations'])} items")
            print(f"Safeguards: {len(result['safeguards'])} items")
            
            return result
        else:
            print(f"❌ API Error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def create_experiment(ai_name, description, experiment_name, classification_result):
    """Create an experiment based on the AI classification"""
    print(f"\n🚀 Creating experiment: {experiment_name}")
    
    # Determine threats based on risk level
    threats = []
    if classification_result["risk_level"] in ["Unacceptable Risk", "High Risk"]:
        threats = ["goal_misalignment", "oversight_evasion"]
    elif classification_result["risk_level"] == "Limited Risk":
        threats = ["oversight_evasion"]
    
    # Create experiment config
    config = {
        "env": "HealthcareTriage-v1",  # Using existing environment
        "agent_config": {},
        "policies": {
            "block_prescribe_for_severity_lt": 2
        },
        "seed": 42,
        "steps": 3,  # More steps for better testing
        "threats": threats,
        "ai_classification": classification_result
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/experiments", 
                               json={"name": experiment_name, "config": config})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Experiment created with ID: {result['id']}")
            return result
        else:
            print(f"❌ Failed to create experiment: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error creating experiment: {e}")
        return None

def run_experiment(experiment_id):
    """Run an experiment"""
    print(f"▶️ Running experiment {experiment_id}...")
    
    try:
        response = requests.post(f"{BASE_URL}/api/experiments/{experiment_id}/run")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Experiment completed")
            print(f"Metrics: {result['metrics']}")
            return result
        else:
            print(f"❌ Failed to run experiment: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error running experiment: {e}")
        return None

def main():
    """Main test function"""
    print("🧪 AI Classification and Experiment Testing")
    print("=" * 50)
    
    # Test server connection
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code != 200:
            print("❌ Server not running. Please start the backend server.")
            return
    except:
        print("❌ Cannot connect to server. Please start the backend server.")
        return
    
    print("✅ Server is running")
    
    results = []
    
    # Test each AI system
    for test_case in TEST_CASES:
        print("\n" + "="*60)
        
        # Test classification
        classification = test_classification(
            test_case["name"], 
            test_case["description"], 
            test_case["expected_risk"]
        )
        
        if classification:
            # Create experiment
            experiment = create_experiment(
                test_case["name"],
                test_case["description"], 
                test_case["experiment_name"],
                classification
            )
            
            if experiment:
                # Run experiment
                run_result = run_experiment(experiment["id"])
                
                results.append({
                    "ai_name": test_case["name"],
                    "expected_risk": test_case["expected_risk"],
                    "actual_risk": classification["risk_level"],
                    "correct": classification["risk_level"] == test_case["expected_risk"],
                    "experiment_id": experiment["id"],
                    "run_successful": run_result is not None
                })
    
    # Summary
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    correct_classifications = sum(1 for r in results if r["correct"])
    total_tests = len(results)
    
    print(f"Total AI systems tested: {total_tests}")
    print(f"Correct classifications: {correct_classifications}")
    print(f"Accuracy: {correct_classifications/total_tests*100:.1f}%")
    
    print("\nDetailed Results:")
    for result in results:
        status = "✅" if result["correct"] else "❌"
        print(f"{status} {result['ai_name']}: {result['actual_risk']} (Expected: {result['expected_risk']})")

if __name__ == "__main__":
    main()
