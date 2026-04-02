#!/usr/bin/env python3
"""
Simple test for autoresearch without literature KG issues
"""

import sys
from pathlib import Path

# Add ARP v5 modules
ARP_V5_DIR = Path(__file__).parent
sys.path.insert(0, str(ARP_V5_DIR))

from autoresearch_loop import AutoresearchLoop
from arp_v5_orchestrator import ARP51Orchestrator

def test_quick_mode():
    """Test with quick mode to avoid literature KG issues"""
    print("Testing ARP v5.1 quick mode...")
    
    # Create test output directory
    output_dir = Path("./output_test")
    output_dir.mkdir(exist_ok=True)
    
    # Initialize autoresearch
    loop = AutoresearchLoop(
        output_dir=output_dir,
        max_iterations=3,
        max_parallel=1,
        budget_per_run=10.0,
        use_experiments=False  # Disable experiments for quick test
    )
    
    # Run with specific topics to avoid random issues
    topics = ["SIRT3 mitophagy test", "GLP-1 receptor test"]
    
    results = loop.run(topics=topics)
    
    print(f"Results: {len(results)} iterations completed")
    for r in results:
        print(f"  Iteration {r.iteration}: {r.topic} - {r.status}")
    
    return results

if __name__ == "__main__":
    test_quick_mode()