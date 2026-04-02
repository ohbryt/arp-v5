#!/usr/bin/env python3
"""
ARP v5.1 — Main Orchestrator

Upgraded from v5.0 with:
- Dynamic Literature KG (real-time PubMed/Semantic Scholar)
- Enhanced Tree Search (AIDE-based)
- Multi-model cost optimization
- Paper quality review

Usage:
    python3 arp_v5_orchestrator.py --topic "SIRT3 mitophagy research"
"""

import argparse
import json
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

# Add ARP v4/v5 modules to path
ARP_V4_DIR = Path(__file__).parent.parent / "arp-v4"
ARP_V5_DIR = Path(__file__).parent
sys.path.insert(0, str(ARP_V5_DIR))
sys.path.insert(0, str(ARP_V4_DIR))

# Import ARP v4 components
try:
    from arp_v4.reasoning import ReasoningAgent, ChainOfVerification
    from arp_v4.subagent import SubAgentRunner
    ARP_V4_AVAILABLE = True
except ImportError:
    ARP_V4_AVAILABLE = False

# Import ARP v5.1 new components
from literature_kg import DynamicLiteratureKG
from enhanced_treesearch import EnhancedTreeSearch, ExperimentManager


def print_banner(text: str):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")


def print_section(title: str):
    print(f"\n{'─'*70}")
    print(f"  {title}")
    print(f"{'─'*70}")


class ARP51Orchestrator:
    """
    ARP v5.1 Main Orchestrator.
    
    Upgraded pipeline:
    1. Topic → Deep Reasoning (ARP v4)
    2. Reasoning → Literature KG (Dynamic PubMed)
    3. KG Context → Hypothesis Generation
    4. Hypotheses → Enhanced Tree Search (AIDE)
    5. Best Results → Paper Generation (AI Scientist-v2)
    6. Paper → Self-Review
    """
    
    def __init__(
        self,
        s2_api_key: str = "",
        use_gpu: bool = False,
        budget_limit: float = 30.0
    ):
        # API keys
        self.s2_api_key = s2_api_key or os.environ.get("S2_API_KEY", "")
        
        # Budget tracking
        self.budget_limit = budget_limit
        self.total_cost = 0.0
        
        # Initialize components
        self.reasoning_agent = None
        self.subagent_runner = None
        self.literature_kg = None
        self.tree_search = None
        self.experiment_manager = None
        
        self._init_components()
        
    def _init_components(self):
        """Initialize all pipeline components."""
        print("Initializing ARP v5.1 components...")
        
        # ARP v4 components
        if ARP_V4_AVAILABLE:
            try:
                self.reasoning_agent = ReasoningAgent()
                self.subagent_runner = SubAgentRunner()
                print("  ✅ ARP v4 Reasoning + SubAgents")
            except Exception as e:
                print(f"  ⚠️  ARP v4 partially available: {e}")
        else:
            print("  ⚠️  ARP v4 not available")
        
        # ARP v5.1 new components
        try:
            self.literature_kg = DynamicLiteratureKG(s2_api_key=self.s2_api_key)
            print("  ✅ Dynamic Literature KG")
        except Exception as e:
            print(f"  ⚠️  Literature KG error: {e}")
        
        try:
            self.tree_search = EnhancedTreeSearch(
                num_workers=3,
                max_nodes=21,
                confidence_threshold=0.7
            )
            self.experiment_manager = self.tree_search.experiment_manager
            print("  ✅ Enhanced Tree Search (AIDE-based)")
        except Exception as e:
            print(f"  ⚠️  Tree Search error: {e}")
        
        print()
        
    def phase1_reasoning(self, topic: str) -> Dict:
        """
        Phase 1: Deep reasoning on topic.
        
        Uses ARP v4's System 2 reasoning with Chain-of-Verification.
        """
        print_section("🧠 Phase 1: Deep Reasoning (ARP v4)")
        
        if not self.reasoning_agent:
            return {"reasoning": None, "verified_claims": []}
        
        print(f"Analyzing: {topic}")
        
        # System 2 reasoning
        reasoning_result = self.reasoning_agent.think(
            question=f"Provide a deep analysis of: {topic}",
            context="This is for an autonomous research pipeline. "
                   "Focus on: key open questions, potential hypotheses, "
                   "relevant prior work, and methodological approaches.",
            verify_each=True
        )
        
        # Chain of Verification
        cov = ChainOfVerification()
        verified = cov.verify(reasoning_result)
        
        print(f"  Reasoning steps: {len(self.reasoning_agent.steps)}")
        print(f"  Verified claims: {len(verified['verified_claims'])}")
        
        return {
            "reasoning": reasoning_result,
            "verified_claims": verified.get('verified_claims', []),
            "uncertainties": verified.get('uncertainties', [])
        }
    
    def phase2_literature_kg(
        self,
        topic: str,
        reasoning_context: str = "",
        days_back: int = 180
    ) -> Dict:
        """
        Phase 2: Dynamic Literature Knowledge Graph.
        
        Searches PubMed and Semantic Scholar for recent papers.
        """
        print_section("📚 Phase 2: Dynamic Literature KG")
        
        if not self.literature_kg:
            return {"context": None, "papers_found": 0}
        
        # Extract key entities from reasoning
        key_entities = self._extract_key_entities(reasoning_context)
        
        print(f"Searching recent literature (last {days_back} days)...")
        print(f"Key entities: {key_entities}")
        
        # Get literature context
        context = self.literature_kg.get_context(
            query=topic,
            days_back=days_back,
            max_papers=10
        )
        
        # Count papers found
        papers_found = len([
            line for line in context.split('\n') 
            if line.strip().startswith('###')
        ])
        
        print(f"  Found context from ~{papers_found} papers")
        print(f"  Cost tracked: ${self._estimate_cost('literature_search'):.4f}")
        
        return {
            "context": context,
            "papers_found": papers_found,
            "key_entities": key_entities
        }
    
    def phase3_hypothesis_generation(
        self,
        topic: str,
        reasoning_context: Dict,
        literature_context: str
    ) -> Dict:
        """
        Phase 3: Multi-Agent Hypothesis Generation.
        
        Extracts hypotheses from:
        1. Literature abstracts (primary - new!)
        2. Reasoning claims (if available)
        3. Key entities + topic combination
        """
        print_section("💡 Phase 3: Hypothesis Generation")
        
        hypotheses = []
        
        # ─── 1. Extract from Literature Context (PRIMARY) ───
        if literature_context:
            lit_hyps = self._extract_hypotheses_from_literature(topic, literature_context)
            hypotheses.extend(lit_hyps)
        
        # ─── 2. Use reasoning claims as seed ───
        verified_claims = reasoning_context.get("verified_claims", [])
        for i, claim in enumerate(verified_claims[:5]):
            hypothesis = {
                "id": f"hyp_reasoning_{i+1}",
                "text": f"Can we validate that {claim}?",
                "source": "reasoning",
                "novelty": 0.6,
                "confidence": 0.7
            }
            hypotheses.append(hypothesis)
        
        # ─── 3. Generate from Topic + Key Entities ───
        topic_hyps = self._generate_hypotheses_from_topic(topic, literature_context)
        hypotheses.extend(topic_hyps)
        
        # ─── Score and Rank ───
        for h in hypotheses:
            h["combined_score"] = (
                h["novelty"] * 0.4 + 
                h["confidence"] * 0.6
            )
        
        # Deduplicate by similar text
        hypotheses = self._deduplicate_hypotheses(hypotheses)
        
        # Sort by score
        hypotheses.sort(key=lambda x: x["combined_score"], reverse=True)
        
        # Limit to top 10
        hypotheses = hypotheses[:10]
        
        print(f"  Generated {len(hypotheses)} hypotheses")
        for h in hypotheses[:5]:
            print(f"    [{h['id']}] score={h['combined_score']:.2f} - {h['text'][:60]}...")
        
        return {
            "hypotheses": hypotheses,
            "top_hypothesis": hypotheses[0] if hypotheses else None
        }
    
    def _extract_hypotheses_from_literature(self, topic: str, context: str) -> List[Dict]:
        """Extract potential hypotheses from literature context."""
        hypotheses = []
        
        # Patterns that suggest potential hypotheses
        hypothesis_patterns = [
            r'(may|might|could|would)\s+(.+?)[.]',
            r'(suggest|hypothesize|predict|indicate)\s+(?:that\s+)?(.+?)[.]',
            r'(potential|novel|new)\s+(.+?)[.]',
            r'(target|mechanism)\s+of\s+(.+?)[,]',
            r'(regulate|modulate|activate|inhibit)\s+(.+?)[,]',
            r'improves?\s+(.+?)[.]',
            r'reduces?\s+(.+?)[.]',
            r'increases?\s+(.+?)[.]',
            r'decreases?\s+(.+?)[.]',
            r'treatment\s+for\s+(.+?)[.]',
            r'therapeutic\s+(.+?)[.]',
        ]
        
        import re
        
        # Extract sentences with potential
        sentences = context.split('.')
        
        for i, sent in enumerate(sentences):
            sent = sent.strip()
            if len(sent) < 20 or len(sent) > 300:
                continue
            
            sent_lower = sent.lower()
            
            # Check for hypothesis indicators
            indicators = [
                'may', 'might', 'could', 'suggest', 'hypothesize',
                'predict', 'potential', 'novel', 'therapeutic',
                'target', 'mechanism', 'regulate', 'modulate'
            ]
            
            if any(ind in sent_lower for ind in indicators):
                # Extract key phrase
                key_phrase = sent[:150].strip()
                
                # Calculate novelty (how specific to topic)
                topic_words = set(topic.lower().split())
                sent_words = set(sent_lower.split())
                overlap = len(topic_words & sent_words)
                novelty = min(1.0, 0.3 + (overlap * 0.1))
                
                hypothesis = {
                    "id": f"hyp_lit_{i+1}",
                    "text": key_phrase,
                    "source": "literature",
                    "novelty": novelty,
                    "confidence": 0.5 + (novelty * 0.3)
                }
                hypotheses.append(hypothesis)
        
        return hypotheses[:5]  # Limit to top 5 from literature
    
    def _generate_hypotheses_from_topic(self, topic: str, context: str) -> List[Dict]:
        """Generate hypotheses based on topic and key entities."""
        hypotheses = []
        
        # Extract entities from context
        entities = []
        if context:
            import re
            # Gene symbols
            genes = re.findall(r'\b[A-Z]{2,5}[0-9]*\b', context)
            entities.extend(genes[:5])
        
        # Topic words
        topic_words = topic.split()
        
        # Generate structured hypotheses based on topic type
        topic_lower = topic.lower()
        
        if 'cancer' in topic_lower or 'tumor' in topic_lower or 'carcinoma' in topic_lower:
            # Cancer-related hypotheses
            if entities:
                for gene in entities[:2]:
                    hypotheses.append({
                        "id": f"hyp_topic_{gene}",
                        "text": f"{gene} as therapeutic target in {topic.split(' in ')[-1] if ' in ' in topic else topic}",
                        "source": "topic_entity",
                        "novelty": 0.5,
                        "confidence": 0.5
                    })
            hypotheses.append({
                "id": "hyp_topic_1",
                "text": f"Combination therapy targeting signaling pathways in {topic.split(' in ')[-1] if ' in ' in topic else topic}",
                "source": "topic",
                "novelty": 0.4,
                "confidence": 0.5
            })
        
        elif 'diabetes' in topic_lower or 'obesity' in topic_lower or 'metabolic' in topic_lower:
            # Metabolic hypotheses
            if entities:
                for gene in entities[:2]:
                    hypotheses.append({
                        "id": f"hyp_topic_{gene}",
                        "text": f"{gene} agonists for metabolic disease treatment",
                        "source": "topic_entity",
                        "novelty": 0.5,
                        "confidence": 0.5
                    })
            hypotheses.append({
                "id": "hyp_topic_2",
                "text": f"Novel mechanisms regulating energy metabolism in {topic.split(' in ')[-1] if ' in ' in topic else topic}",
                "source": "topic",
                "novelty": 0.4,
                "confidence": 0.5
            })
        
        elif 'aging' in topic_lower or 'longevity' in topic_lower or 'senescence' in topic_lower:
            # Aging hypotheses
            if entities:
                for gene in entities[:2]:
                    hypotheses.append({
                        "id": f"hyp_topic_{gene}",
                        "text": f"{gene} activation extends healthspan and longevity",
                        "source": "topic_entity",
                        "novelty": 0.5,
                        "confidence": 0.5
                    })
            hypotheses.append({
                "id": "hyp_topic_3",
                "text": f"Targeting conserved longevity pathways in age-related diseases",
                "source": "topic",
                "novelty": 0.4,
                "confidence": 0.5
            })
        
        else:
            # Generic hypotheses
            hypotheses.append({
                "id": "hyp_topic_generic",
                "text": f"Novel mechanistic insights into {topic}",
                "source": "topic",
                "novelty": 0.4,
                "confidence": 0.5
            })
            if entities:
                for gene in entities[:1]:
                    hypotheses.append({
                        "id": f"hyp_topic_{gene}",
                        "text": f"Role of {gene} in {topic}",
                        "source": "topic_entity",
                        "novelty": 0.5,
                        "confidence": 0.5
                    })
        
        return hypotheses
    
    def _deduplicate_hypotheses(self, hypotheses: List[Dict]) -> List[Dict]:
        """Remove duplicate or very similar hypotheses."""
        if not hypotheses:
            return []
        
        unique = []
        seen_texts = set()
        
        for h in hypotheses:
            text_lower = h['text'].lower()[:50]  # Compare first 50 chars
            
            is_duplicate = False
            for seen in seen_texts:
                # Simple similarity check
                matches = sum(1 for a, b in zip(text_lower, seen) if a == b)
                similarity = matches / max(len(text_lower), len(seen), 1)
                if similarity > 0.7:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique.append(h)
                seen_texts.add(text_lower)
        
        return unique
    
    def phase4_tree_search(
        self,
        hypothesis: Dict,
        literature_context: str = ""
    ) -> Dict:
        """
        Phase 4: Enhanced Tree Search (AIDE-based).
        
        Explores hypothesis through agentic experiment execution.
        """
        print_section("🌳 Phase 4: Enhanced Tree Search")
        
        if not self.tree_search:
            return {"status": "unavailable"}
        
        print(f"Testing hypothesis: {hypothesis.get('text', 'Unknown')}")
        print(f"  (This runs experiments - may be slow without GPU)")
        
        # Run tree search (with timeout for demo)
        results = self.tree_search.search(
            hypothesis=hypothesis.get('text', ''),
            context=literature_context,
            max_time_seconds=60  # 1 min for demo, real: much longer
        )
        
        print(f"  Nodes expanded: {results.get('stats', {}).get('nodes_expanded', 0)}")
        print(f"  Successful: {results.get('successful_nodes', 0)}")
        
        # Export tree visualization
        try:
            self.tree_search.export_tree_html(
                str(ARP_V5_DIR / "output" / "tree_viz.html")
            )
        except:
            pass
        
        return results
    
    def phase5_paper_generation(
        self,
        topic: str,
        hypothesis: Dict,
        tree_results: Dict
    ) -> Dict:
        """
        Phase 5: Paper Generation.
        
        Uses simplified PaperGenerator for outline generation.
        Full AI Scientist-v2 requires GPU setup.
        """
        print_section("📄 Phase 5: Paper Generation")
        
        # Import PaperGenerator
        try:
            from paper_generator import PaperGenerator
        except ImportError:
            print("  ⚠️  PaperGenerator not available")
            return {"status": "unavailable"}
        
        # Get hypotheses from previous phase
        hyp_results = self._last_hypothesis_results if hasattr(self, '_last_hypothesis_results') else {}
        hypotheses = hyp_results.get('hypotheses', [])
        
        # Get literature context
        lit_context = ""
        if hasattr(self, '_last_literature_results'):
            lit_context = self._last_literature_results.get('context', '')
        
        # Generate paper
        try:
            generator = PaperGenerator()
            paper = generator.generate(
                topic=topic,
                hypotheses=hypotheses,
                literature_context=lit_context,
                tree_results=tree_results,
                output_dir=str(ARP_V5_DIR / "output" / "papers")
            )
            
            summary = {
                "title": paper.title,
                "hypothesis": hypothesis.get('text', '') if hypothesis else None,
                "hypotheses_count": len(hypotheses),
                "sections_count": len(paper.sections),
                "references_count": len(paper.references),
                "tree_search_results": {
                    "nodes_expanded": tree_results.get('stats', {}).get('nodes_expanded', 0) if tree_results else 0,
                    "successful": tree_results.get('successful_nodes', 0) if tree_results else 0,
                    "best_result": tree_results.get('best_result') if tree_results else None
                },
                "status": "paper_generated",
                "paper_file": str(ARP_V5_DIR / "output" / "papers" / f"{paper.title[:30]}.md")
            }
            
            print(f"  ✅ Paper generated: {paper.title}")
            print(f"  📄 Sections: {len(paper.sections)}, References: {len(paper.references)}")
            
        except Exception as e:
            print(f"  ⚠️  Paper generation error: {e}")
            summary = {
                "status": "error",
                "error": str(e)
            }
        
        # Save summary
        output_file = ARP_V5_DIR / "output" / f"arp51_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(json.dumps(summary, indent=2))
        
        print(f"  Summary saved to: {output_file}")
        
        return summary
    
    def _extract_key_entities(self, text: str) -> list:
        """Extract key entities (genes, diseases, drugs) from text."""
        import re
        
        entities = []
        
        # Handle None or non-string text
        if not text or not isinstance(text, str):
            return entities
        
        # Gene pattern (2-4 uppercase letters + optional numbers)
        genes = re.findall(r'\b[A-Z]{2,4}[0-9]*\b', text)
        entities.extend(genes[:10])  # Limit to 10
        
        # Known biomedical keywords
        keywords = ['cancer', 'diabetes', 'inflammation', 'fibrosis', 'obesity']
        for kw in keywords:
            if kw in text.lower():
                entities.append(kw)
        
        return list(set(entities))[:10]
    
    def _estimate_cost(self, task_type: str) -> float:
        """Estimate cost for task type."""
        costs = {
            "literature_search": 0.01,
            "reasoning": 0.02,
            "hypothesis_gen": 0.50,
            "tree_search": 2.00,
            "paper_writeup": 3.00
        }
        cost = costs.get(task_type, 0.01)
        self.total_cost += cost
        return cost
    
    def run(
        self,
        topic: str,
        mode: str = "full",
        run_experiments: bool = False,
        max_time_seconds: float = 300
    ) -> Dict:
        """
        Run the complete ARP v5.1 pipeline.
        
        Args:
            topic: Research topic
            mode: "quick" (reasoning only), "full" (all phases)
            run_experiments: Run tree search experiments (slow)
            max_time_seconds: Max total runtime
            
        Returns:
            Complete pipeline results
        """
        start_time = datetime.now()
        
        print_banner(f"ARP v5.1 - Enhanced Research Pipeline")
        print(f"Topic: {topic}")
        print(f"Mode: {mode}")
        print(f"Start: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        results = {
            "topic": topic,
            "mode": mode,
            "start_time": start_time.isoformat(),
            "phases": {},
            "total_cost": 0.0
        }
        
        # Phase 1: Reasoning (always)
        reasoning_results = self.phase1_reasoning(topic)
        results["phases"]["reasoning"] = reasoning_results
        
        if mode == "quick":
            return self._finish(results, start_time)
        
        # Phase 2: Literature KG
        lit_context = ""
        if self.literature_kg:
            lit_results = self.phase2_literature_kg(
                topic,
                reasoning_context=reasoning_results.get("reasoning", ""),
                days_back=180
            )
            results["phases"]["literature_kg"] = lit_results
            lit_context = lit_results.get("context", "")
        
        # Save literature results for phase5
        self._last_literature_results = lit_results
        
        # Phase 3: Hypothesis Generation
        hyp_results = self.phase3_hypothesis_generation(
            topic,
            reasoning_results,
            lit_context
        )
        results["phases"]["hypotheses"] = hyp_results
        
        # Save hypothesis results for phase5
        self._last_hypothesis_results = hyp_results
        
        # Phase 4: Tree Search (optional - slow)
        tree_results = {"status": "skipped"}
        if run_experiments:
            top_hyp = hyp_results.get("top_hypothesis", {})
            tree_results = self.phase4_tree_search(top_hyp, lit_context)
            results["phases"]["tree_search"] = tree_results
        else:
            print_section("⏭️  Phase 4: Tree Search (skipped - use --experiments)")
        
        # Phase 5: Paper Generation (summary only)
        paper_results = self.phase5_paper_generation(topic, hyp_results.get("top_hypothesis", {}), tree_results)
        results["phases"]["paper"] = paper_results
        
        return self._finish(results, start_time)
    
    def _finish(self, results: Dict, start_time: datetime) -> Dict:
        """Finalize and save results."""
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        results["end_time"] = end_time.isoformat()
        results["duration_seconds"] = duration
        results["total_cost"] = self.total_cost
        
        print_banner(f"ARP v5.1 Complete!")
        print(f"Duration: {duration:.1f} seconds")
        print(f"Total Cost: ${self.total_cost:.2f}")
        print(f"Topic: {results['topic']}")
        
        # Save results
        output_file = ARP_V5_DIR / "output" / f"arp51_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(json.dumps(results, indent=2, default=str))
        print(f"\n💾 Results saved to: {output_file}")
        
        return results


def main():
    parser = argparse.ArgumentParser(
        description="ARP v5.1 - Enhanced Autonomous Research Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Quick reasoning only
  python3 arp_v5_orchestrator.py --topic "SIRT3 mitophagy" --mode quick

  # Full pipeline (no experiments)
  python3 arp_v5_orchestrator.py --topic "novel cancer therapy"

  # Full with experiments (slow)
  python3 arp_v5_orchestrator.py --topic "new drug target" --experiments
        """
    )
    parser.add_argument("--topic", required=True, help="Research topic")
    parser.add_argument(
        "--mode",
        choices=["quick", "full"],
        default="full",
        help="Pipeline mode"
    )
    parser.add_argument(
        "--experiments",
        action="store_true",
        help="Run tree search experiments (slow)"
    )
    parser.add_argument(
        "--s2-key",
        help="Semantic Scholar API key"
    )
    parser.add_argument(
        "--budget",
        type=float,
        default=30.0,
        help="Max budget (USD)"
    )
    
    args = parser.parse_args()
    
    orchestrator = ARP51Orchestrator(
        s2_api_key=args.s2_key or "",
        budget_limit=args.budget
    )
    
    results = orchestrator.run(
        topic=args.topic,
        mode=args.mode,
        run_experiments=args.experiments
    )
    
    # Print summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Topic: {results['topic']}")
    print(f"Mode: {results['mode']}")
    print(f"Duration: {results['duration_seconds']:.1f}s")
    print(f"Cost: ${results['total_cost']:.2f}")
    
    if "hypotheses" in results["phases"]:
        hyps = results["phases"]["hypotheses"].get("hypotheses", [])
        print(f"Hypotheses generated: {len(hyps)}")
        if hyps:
            print(f"Top hypothesis: {hyps[0]['text'][:80]}...")


if __name__ == "__main__":
    main()
