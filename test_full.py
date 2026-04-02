#!/usr/bin/env python3
"""
Test ARP v5.1 with full mode
"""

import sys
from pathlib import Path

# Add ARP v5 modules
ARP_V5_DIR = Path(__file__).parent
sys.path.insert(0, str(ARP_V5_DIR))

from arp_v5_orchestrator import ARP51Orchestrator

def test_full_mode():
    """Test with full mode including literature KG"""
    print("Testing ARP v5.1 full mode...")
    
    # Initialize orchestrator
    orchestrator = ARP51Orchestrator(
        s2_api_key="",
        budget_limit=10.0
    )
    
    # Run full mode
    results = orchestrator.run(
        topic="SIRT3 mitophagy",
        mode="full"
    )
    
    print(f"\nFull mode completed!")
    print(f"Duration: {results['duration_seconds']:.2f}s")
    print(f"Cost: ${results['total_cost']:.2f}")
    
    return results

if __name__ == "__main__":
    test_full_mode()