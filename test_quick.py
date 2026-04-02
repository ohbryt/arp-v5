#!/usr/bin/env python3
"""
Test ARP v5.1 with quick mode only
"""

import sys
from pathlib import Path

# Add ARP v5 modules
ARP_V5_DIR = Path(__file__).parent
sys.path.insert(0, str(ARP_V5_DIR))

from arp_v5_orchestrator import ARP51Orchestrator

def test_quick_mode():
    """Test with quick mode"""
    print("Testing ARP v5.1 quick mode only...")
    
    # Initialize orchestrator
    orchestrator = ARP51Orchestrator(
        s2_api_key="",
        budget_limit=10.0
    )
    
    # Run quick mode only
    results = orchestrator.run(
        topic="SIRT3 mitophagy test",
        mode="quick"
    )
    
    print(f"Quick mode completed: {results}")
    return results

if __name__ == "__main__":
    test_quick_mode()