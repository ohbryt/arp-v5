#!/usr/bin/env python3
"""
ARP v5.1 — Autoresearch Loop

Runs the ARP v5.1 pipeline multiple times to:
1. Generate diverse research topics
2. Run full pipeline on each
3. Track best results

Usage:
    python3 autoresearch_loop.py --iterations 10
    python3 autoresearch_loop.py --topics "SIRT3,GLP-1,EGFR" --iterations 5
"""

import argparse
import json
import sys
import os
import random
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed

# Add ARP v5 modules
ARP_V5_DIR = Path(__file__).parent
sys.path.insert(0, str(ARP_V5_DIR))

from arp_v5_orchestrator import ARP51Orchestrator


@dataclass
class AutoresearchResult:
    """Result of a single autoresearch iteration."""
    iteration: int
    topic: str
    status: str
    start_time: str
    end_time: str
    duration_seconds: float
    cost: float
    hypotheses_generated: int
    papers_generated: int
    output_file: Optional[str] = None
    error: Optional[str] = None
    score: float = 0.0
    
    def to_dict(self) -> dict:
        return {
            "iteration": self.iteration,
            "topic": self.topic,
            "status": self.status,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": self.duration_seconds,
            "cost": self.cost,
            "hypotheses_generated": self.hypotheses_generated,
            "papers_generated": self.papers_generated,
            "output_file": self.output_file,
            "error": self.error,
            "score": self.score
        }


# Predefined research topics for biomedical research
RESEARCH_TOPICS = [
    "SIRT3 mitophagy in aging",
    "GLP-1 receptor agonism in obesity",
    "EGFR inhibitors in lung cancer resistance",
    "PPAR-alpha activation in NAFLD",
    "THR-beta agonists for NASH",
    "CD47-SIRPalpha checkpoint blockade",
    "KRAS G12C inhibitor resistance mechanisms",
    "ADC药物 in breast cancer",
    "Treg cell infiltration in tumor microenvironment",
    "mTORC1 in renal cell carcinoma",
    "FOXO3 longevity pathways",
    "NLRP3 inflammasome in metabolic disease",
    "AMPK activation in sarcopenia",
    "FGF21 analogs in metabolic syndrome",
    "SGLT2 inhibitors in heart failure",
    "PCSK9 targeting for cardiovascular disease",
    "Autophagy induction in neurodegenerative disease",
    "Beta-catenin in colorectal cancer",
    "PD-1/PD-L1 combination therapy",
    "STING agonist in immunotherapy",
]


class AutoresearchLoop:
    """
    Automated research loop for ARP v5.1.
    
    Runs multiple iterations of the research pipeline,
    tracking best results and optimizing for novelty.
    """
    
    def __init__(
        self,
        output_dir: Path,
        max_iterations: int = 10,
        max_parallel: int = 2,
        budget_per_run: float = 30.0,
        use_experiments: bool = False
    ):
        self.output_dir = output_dir
        self.max_iterations = max_iterations
        self.max_parallel = max_parallel
        self.budget_per_run = budget_per_run
        self.use_experiments = use_experiments
        
        self.results: List[AutoresearchResult] = []
        self.best_score = 0.0
        self.best_result: Optional[AutoresearchResult] = None
        
        # Create output directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_dir = output_dir / f"run_{timestamp}"
        self.run_dir.mkdir(parents=True, exist_ok=True)
        
    def _select_topic(self, iteration: int, used_topics: set) -> str:
        """Select a topic for iteration."""
        # Filter out used topics
        available = [t for t in RESEARCH_TOPICS if t not in used_topics]
        
        if not available:
            # If all topics used, generate variation
            base = random.choice(RESEARCH_TOPICS)
            return f"{base} variant {iteration}"
        
        return random.choice(available)
    
    def _run_single_iteration(
        self,
        iteration: int,
        topic: str,
        s2_api_key: str = ""
    ) -> AutoresearchResult:
        """Run a single iteration of the pipeline."""
        start_time = datetime.now()
        
        result = AutoresearchResult(
            iteration=iteration,
            topic=topic,
            status="running",
            start_time=start_time.isoformat(),
            end_time="",
            duration_seconds=0.0,
            cost=0.0,
            hypotheses_generated=0,
            papers_generated=0
        )
        
        print(f"\n{'='*70}")
        print(f"  Iteration {iteration}/{self.max_iterations}: {topic}")
        print(f"{'='*70}")
        
        try:
            # Initialize orchestrator
            orchestrator = ARP51Orchestrator(
                s2_api_key=s2_api_key,
                budget_limit=self.budget_per_run
            )
            
            # Run pipeline (use full mode for richness)
            pipeline_results = orchestrator.run(
                topic=topic,
                mode="full",
                run_experiments=self.use_experiments
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Extract metrics
            hypotheses = 0
            papers = 0
            tree_nodes = 0
            tree_successful = 0
            
            if "hypotheses" in pipeline_results.get("phases", {}):
                hypotheses = len(
                    pipeline_results["phases"]["hypotheses"].get("hypotheses", [])
                )
            
            if "paper" in pipeline_results.get("phases", {}):
                papers = 1  # Paper was generated (or summary)
            
            # Extract tree search metrics
            if "tree_search" in pipeline_results.get("phases", {}):
                tree_stats = pipeline_results["phases"]["tree_search"].get("stats", {})
                tree_nodes = tree_stats.get("nodes_expanded", 0)
                tree_successful = tree_stats.get("successful_experiments", 0)
            
            # Calculate score
            # Components: hypotheses(10) + papers(50) + tree_nodes(20) + tree_success(30) + duration(-)
            score = (
                hypotheses * 10 +           # 10 points per hypothesis
                papers * 50 +               # 50 points for paper generation
                tree_nodes * 20 +           # 20 points per tree node expanded
                tree_successful * 30 +      # 30 points per successful experiment
                (1 / (duration + 1)) * 10 - # duration bonus
                pipeline_results.get("total_cost", 0) * 0.5  # cost penalty
            )
            
            result.status = "success"
            result.end_time = end_time.isoformat()
            result.duration_seconds = duration
            result.cost = pipeline_results.get("total_cost", 0)
            result.hypotheses_generated = hypotheses
            result.papers_generated = papers
            result.score = score
            
            # Save output
            output_file = self.run_dir / f"iter{iteration:02d}_{self._sanitize(topic)}.json"
            output_file.write_text(json.dumps(pipeline_results, indent=2, default=str))
            result.output_file = str(output_file)
            
            print(f"  ✅ Complete: {duration:.1f}s, cost=${result.cost:.2f}, score={score:.1f}")
            
        except Exception as e:
            end_time = datetime.now()
            result.status = "failed"
            result.end_time = end_time.isoformat()
            result.duration_seconds = (end_time - start_time).total_seconds()
            result.error = str(e)
            result.score = 0.0
            
            print(f"  ❌ Failed: {e}")
        
        return result
    
    def _sanitize(self, text: str) -> str:
        """Sanitize text for filename."""
        return "".join(c if c.isalnum() else "_" for c in text[:30])
    
    def run(self, topics: List[str] = None, s2_api_key: str = "") -> List[AutoresearchResult]:
        """
        Run the autoresearch loop.
        
        Args:
            topics: Optional list of specific topics to use
            s2_api_key: Semantic Scholar API key
            
        Returns:
            List of results from all iterations
        """
        print(f"\n{'#'*70}")
        print(f"#  ARP v5.1 Autoresearch Loop")
        print(f"#  Iterations: {self.max_iterations}")
        print(f"#  Parallel: {self.max_parallel}")
        print(f"#  Budget per run: ${self.budget_per_run}")
        print(f"#  Experiments: {'Yes' if self.use_experiments else 'No'}")
        print(f"#  Output: {self.run_dir}")
        print(f"{'#'*70}")
        
        used_topics = set()
        self.results = []
        
        # Select topics for each iteration
        if topics:
            iteration_topics = topics[:self.max_iterations]
        else:
            iteration_topics = []
            for i in range(self.max_iterations):
                topic = self._select_topic(i + 1, used_topics)
                iteration_topics.append(topic)
                used_topics.add(topic)
        
        # Run iterations (with parallelism control)
        with ThreadPoolExecutor(max_workers=self.max_parallel) as executor:
            futures = {}
            
            for i, topic in enumerate(iteration_topics, 1):
                future = executor.submit(
                    self._run_single_iteration,
                    i,
                    topic,
                    s2_api_key
                )
                futures[future] = (i, topic)
            
            # Collect results as they complete
            for future in as_completed(futures):
                i, topic = futures[future]
                result = future.result()
                self.results.append(result)
                
                # Track best
                if result.score > self.best_score:
                    self.best_score = result.score
                    self.best_result = result
        
        # Sort by iteration
        self.results.sort(key=lambda x: x.iteration)
        
        return self.results
    
    def save_summary(self) -> Path:
        """Save summary of all results."""
        summary = {
            "run_timestamp": self.run_dir.name,
            "max_iterations": self.max_iterations,
            "completed": len([r for r in self.results if r.status == "success"]),
            "failed": len([r for r in self.results if r.status == "failed"]),
            "total_cost": sum(r.cost for r in self.results),
            "total_duration": sum(r.duration_seconds for r in self.results),
            "best_result": self.best_result.to_dict() if self.best_result else None,
            "all_results": [r.to_dict() for r in self.results]
        }
        
        summary_file = self.run_dir / "summary.json"
        summary_file.write_text(json.dumps(summary, indent=2))
        
        # Also save as markdown report
        md_file = self.run_dir / "report.md"
        self._save_markdown_report(md_file, summary)
        
        print(f"\n💾 Summary saved to: {summary_file}")
        print(f"📊 Report saved to: {md_file}")
        
        return summary_file
    
    def _save_markdown_report(self, path: Path, summary: dict):
        """Generate markdown report."""
        lines = [
            f"# ARP v5.1 Autoresearch Report",
            f"",
            f"**Run:** {summary['run_timestamp']}",
            f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"## Summary",
            f"",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Iterations | {summary['max_iterations']} |",
            f"| Completed | {summary['completed']} |",
            f"| Failed | {summary['failed']} |",
            f"| Total Cost | ${summary['total_cost']:.2f} |",
            f"| Total Time | {summary['total_duration']:.1f}s |",
            f"",
        ]
        
        # Best result
        if summary['best_result']:
            best = summary['best_result']
            lines.extend([
                f"## Best Result",
                f"",
                f"**Topic:** {best['topic']}",
                f"**Score:** {best['score']:.1f}",
                f"**Cost:** ${best['cost']:.2f}",
                f"**Duration:** {best['duration_seconds']:.1f}s",
                f"**Hypotheses:** {best['hypotheses_generated']}",
                f"",
            ])
        
        # All results table
        lines.extend([
            f"## All Results",
            f"",
            f"| # | Topic | Status | Score | Cost | Duration |",
            f"|---|-------|--------|-------|------|---------|",
        ])
        
        for r in summary['all_results']:
            status_emoji = "✅" if r['status'] == 'success' else "❌"
            lines.append(
                f"| {r['iteration']} | {r['topic'][:40]} | {status_emoji} | "
                f"{r['score']:.1f} | ${r['cost']:.2f} | {r['duration_seconds']:.1f}s |"
            )
        
        lines.append("")
        
        path.write_text("\n".join(lines))


def main():
    parser = argparse.ArgumentParser(
        description="ARP v5.1 Autoresearch Loop",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run 10 iterations with random topics
  python3 autoresearch_loop.py --iterations 10

  # Run 5 iterations on specific topics
  python3 autoresearch_loop.py --topics "SIRT3,GLP-1,EGFR" --iterations 5

  # Run with experiments (slower)
  python3 autoresearch_loop.py --iterations 3 --experiments
        """
    )
    parser.add_argument(
        "--iterations", "-n",
        type=int,
        default=10,
        help="Number of iterations (default: 10)"
    )
    parser.add_argument(
        "--topics",
        type=str,
        help="Comma-separated topics (overrides random selection)"
    )
    parser.add_argument(
        "--parallel", "-p",
        type=int,
        default=2,
        help="Max parallel runs (default: 2)"
    )
    parser.add_argument(
        "--budget",
        type=float,
        default=30.0,
        help="Budget per run in USD (default: 30)"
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
        "--output",
        type=str,
        default="./output",
        help="Output directory"
    )
    
    args = parser.parse_args()
    
    # Parse topics
    topics = None
    if args.topics:
        topics = [t.strip() for t in args.topics.split(",")]
    
    # Get API key
    s2_key = args.s2_key or os.environ.get("S2_API_KEY", "")
    
    # Initialize and run
    loop = AutoresearchLoop(
        output_dir=Path(args.output),
        max_iterations=args.iterations,
        max_parallel=args.parallel,
        budget_per_run=args.budget,
        use_experiments=args.experiments
    )
    
    results = loop.run(topics=topics, s2_api_key=s2_key)
    
    # Save summary
    summary_file = loop.save_summary()
    
    # Print best result
    if loop.best_result:
        print(f"\n🏆 Best Result: {loop.best_result.topic}")
        print(f"   Score: {loop.best_result.score:.1f}")
        print(f"   Cost: ${loop.best_result.cost:.2f}")


if __name__ == "__main__":
    main()
