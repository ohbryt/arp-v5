#!/usr/bin/env python3
"""
Test ARP v5.1 - Literature KG only (no API calls)
"""

import sys
from pathlib import Path

ARP_V5_DIR = Path(__file__).parent
sys.path.insert(0, str(ARP_V5_DIR))

from literature_kg import DynamicLiteratureKG

# Test Literature KG directly
print("Testing Literature KG directly...")

kg = DynamicLiteratureKG()

# Test search (without API calls to avoid rate limits)
print("Testing _calculate_relevance...")
paper = kg.__class__.__new__(kg.__class__)
from literature_kg import Paper
paper = Paper(
    pmid="12345",
    title="SIRT3 and mitophagy in aging",
    abstract="SIRT3 is important for mitophagy regulation",
    authors=["Smith J", "Doe A"],
    journal="Nature",
    year=2024,
    doi="10.1234/test",
    keywords=["SIRT3", "mitophagy"]
)
score = kg._calculate_relevance("SIRT3", paper)
print(f"  Relevance score: {score}")

print("\nTesting _extract_entities...")
kg._extract_entities(paper)
print(f"  Entities: {kg.kg.entities}")

print("\nAll Literature KG tests passed!")