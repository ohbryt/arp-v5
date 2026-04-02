#!/usr/bin/env python3
"""
Test ARP v5.1 with S2 API key
"""

import sys
from pathlib import Path

ARP_V5_DIR = Path(__file__).parent
sys.path.insert(0, str(ARP_V5_DIR))

from arp_v5_orchestrator import ARP51Orchestrator

def test_with_s2():
    """Test with Semantic Scholar API key"""
    print("Testing ARP v5.1 with S2 API key...")
    
    orchestrator = ARP51Orchestrator(
        s2_api_key="Z6w2vJWXoG3ndpvfqdd0Ea2fu37UjUPG78UJcsf5",
        budget_limit=10.0
    )
    
    results = orchestrator.run(
        topic="SIRT3 mitophagy",
        mode="full"
    )
    
    print(f"\n✅ Complete!")
    print(f"Duration: {results['duration_seconds']:.2f}s")
    print(f"Cost: ${results['total_cost']:.2f}")
    
    # Show papers found
    if 'literature_kg' in results['phases']:
        papers = results['phases']['literature_kg'].get('papers_found', 0)
        print(f"Papers found: {papers}")
    
    return results

if __name__ == "__main__":
    test_with_s2()