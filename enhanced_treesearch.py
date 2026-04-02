#!/usr/bin/env python3
"""
ARP v5.1 — Enhanced Tree Search (AIDE-based)

AIDE-based agentic experiment execution with ARP characteristics:
- Best-First Tree Search
- Experiment Manager Agent
- Auto-debugging
- Confidence + novelty scoring

Usage:
    from enhanced_treesearch import EnhancedTreeSearch, ExperimentNode
    
    search = EnhancedTreeSearch(num_workers=3)
    result = search.search(hypothesis="SIRT3 improves mitophagy in aged cells")
"""

import json
import time
import random
from typing import List, Dict, Optional, Set, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from collections import deque


class NodeStatus(Enum):
    """Status of a tree search node."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    ABANDONED = "abandoned"


@dataclass
class ExperimentResult:
    """Result of an experiment execution."""
    success: bool
    output: str
    error: Optional[str] = None
    metrics: Dict = field(default_factory=dict)
    runtime_seconds: float = 0.0


@dataclass
class ExperimentNode:
    """
    A node in the experiment tree.
    
    Represents a single experiment or sub-experiment in the search.
    """
    node_id: str
    hypothesis: str
    parent_id: Optional[str] = None
    status: NodeStatus = NodeStatus.PENDING
    
    # Experiment details
    experiment_code: str = ""
    experiment_type: str = ""
    parameters: Dict = field(default_factory=dict)
    
    # Results
    result: Optional[ExperimentResult] = None
    children: List[str] = field(default_factory=list)
    
    # Scoring
    confidence: float = 0.5
    novelty: float = 0.5
    combined_score: float = 0.0
    
    # Debug info
    debug_attempts: int = 0
    max_debug_attempts: int = 3
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "node_id": self.node_id,
            "hypothesis": self.hypothesis,
            "parent_id": self.parent_id,
            "status": self.status.value,
            "experiment_type": self.experiment_type,
            "confidence": self.confidence,
            "novelty": self.novelty,
            "combined_score": self.combined_score,
            "debug_attempts": self.debug_attempts,
            "created_at": self.created_at,
            "completed_at": self.completed_at
        }


class ExperimentManager:
    """
    Experiment Manager Agent.
    
    Coordinates experiment execution, debugging, and evaluation.
    Inspired by AI Scientist-v2's experiment manager.
    """
    
    def __init__(self, llm_client=None):
        self.client = llm_client
        self.execution_history: List[Dict] = []
        
    def plan_experiment(self, hypothesis: str, context: str = "") -> Dict:
        """
        Plan an experiment to test a hypothesis.
        
        Returns experiment plan with code, parameters, expected outcomes.
        """
        # In production, this would use an LLM to generate the experiment
        # For now, return a structured plan
        
        plan = {
            "hypothesis": hypothesis,
            "experiment_type": self._select_experiment_type(hypothesis),
            "code_template": self._get_code_template(hypothesis),
            "parameters": self._extract_parameters(hypothesis),
            "expected_outcomes": self._predict_outcomes(hypothesis),
            "evaluation_metrics": ["accuracy", "f1", "auc"]
        }
        
        return plan
    
    def _select_experiment_type(self, hypothesis: str) -> str:
        """Select appropriate experiment type."""
        h_lower = hypothesis.lower()
        
        if any(kw in h_lower for kw in ["increase", "decrease", "improve", "reduce"]):
            if any(kw in h_lower for kw in ["expression", "activity", "level"]):
                return "expression_analysis"
        if any(kw in h_lower for kw in ["bind", "interaction", "complex"]):
            return "docking_binding"
        if any(kw in h_lower for kw in ["cell", "viability", "toxicity"]):
            return "cell_assay"
        if any(kw in h_lower for kw in ["pathway", "signaling", "mechanism"]):
            return "pathway_analysis"
            
        return "general_experiment"
    
    def _get_code_template(self, hypothesis: str) -> str:
        """Get code template for experiment."""
        return f'''
import numpy as np
import pandas as pd

# Experiment based on hypothesis: {hypothesis}

def run_experiment():
    # TODO: Implement experiment code
    data = generate_synthetic_data()
    result = analyze_data(data)
    return result

if __name__ == "__main__":
    result = run_experiment()
    print(f"Result: {{result}}")
'''
    
    def _extract_parameters(self, hypothesis: str) -> Dict:
        """Extract experiment parameters from hypothesis."""
        return {
            "sample_size": 100,
            "num_replicates": 3,
            "controls": ["negative", "positive"],
            "timepoints": [0, 24, 48, 72]
        }
    
    def _predict_outcomes(self, hypothesis: str) -> List[str]:
        """Predict expected outcomes."""
        return [
            "Significant effect observed",
            "Dose-dependent response",
            "Compatible with existing literature"
        ]
    
    def execute(self, experiment_plan: Dict) -> ExperimentResult:
        """
        Execute a planned experiment.
        
        In production, this would:
        1. Write code to file
        2. Execute in sandbox
        3. Capture output and metrics
        4. Evaluate success/failure
        """
        start_time = time.time()
        
        try:
            # Simulate execution
            output = f"Executed: {experiment_plan['experiment_type']}"
            output += f"\nHypothesis: {experiment_plan['hypothesis']}"
            output += f"\nStatus: Simulated execution (needs GPU for real)"
            
            result = ExperimentResult(
                success=True,
                output=output,
                metrics={"simulated": True},
                runtime_seconds=time.time() - start_time
            )
            
        except Exception as e:
            result = ExperimentResult(
                success=False,
                output="",
                error=str(e),
                runtime_seconds=time.time() - start_time
            )
        
        self.execution_history.append({
            "plan": experiment_plan,
            "result": result.__dict__,
            "timestamp": datetime.now().isoformat()
        })
        
        return result
    
    def debug(self, failed_node: ExperimentNode, error: str) -> Optional[str]:
        """
        Attempt to debug a failed experiment.
        
        Returns fixed code or None if debug failed.
        """
        if failed_node.debug_attempts >= failed_node.max_debug_attempts:
            return None
        
        # Simple debug logic
        fixed_code = failed_node.experiment_code
        
        # Common fixes
        if "ImportError" in error:
            fixed_code = fixed_code.replace("import wrong_module", "import correct_module")
        if "SyntaxError" in error:
            # Basic syntax fix attempts
            pass
        if "OutOfMemory" in error:
            # Reduce batch size
            fixed_code = fixed_code.replace("batch_size=32", "batch_size=8")
            
        failed_node.debug_attempts += 1
        
        return fixed_code


class EnhancedTreeSearch:
    """
    Enhanced Tree Search for Autonomous Research.
    
    Combines AIDE's best-first search with ARP characteristics:
    - Parallel exploration (multiple workers)
    - Confidence-based pruning
    - Novelty scoring
    - Auto-debugging
    
    Usage:
        search = EnhancedTreeSearch(
            num_workers=3,
            max_nodes=21,
            confidence_threshold=0.7
        )
        result = search.search("SIRT3 improves mitophagy")
    """
    
    def __init__(
        self,
        num_workers: int = 3,
        max_nodes: int = 21,
        max_depth: int = 5,
        confidence_threshold: float = 0.7,
        novelty_bonus: float = 0.2,
        debug_prob: float = 0.5,
        experiment_manager: Optional[ExperimentManager] = None
    ):
        self.num_workers = num_workers
        self.max_nodes = max_nodes
        self.max_depth = max_depth
        self.confidence_threshold = confidence_threshold
        self.novelty_bonus = novelty_bonus
        self.debug_prob = debug_prob
        
        self.experiment_manager = experiment_manager or ExperimentManager()
        
        # Tree state
        self.nodes: Dict[str, ExperimentNode] = {}
        self.root_id: Optional[str] = None
        self.search_stats: Dict = {
            "nodes_expanded": 0,
            "nodes_pruned": 0,
            "successful_experiments": 0,
            "failed_experiments": 0
        }
        
    def _generate_node_id(self) -> str:
        """Generate unique node ID."""
        return f"node_{len(self.nodes)}_{int(time.time() * 1000)}"
    
    def _calculate_combined_score(self, node: ExperimentNode) -> float:
        """
        Calculate combined score for node selection.
        
        Combines confidence and novelty.
        """
        # Base: confidence score
        score = node.confidence
        
        # Bonus: novelty (encourages exploration)
        score += node.novelty * self.novelty_bonus
        
        # Penalty: depth (prefer shallow, high-confidence nodes)
        depth = self._get_node_depth(node)
        score -= depth * 0.05
        
        return score
    
    def _get_node_depth(self, node: ExperimentNode) -> int:
        """Get depth of node in tree."""
        depth = 0
        current = node
        while current.parent_id and current.parent_id in self.nodes:
            depth += 1
            current = self.nodes[current.parent_id]
        return depth
    
    def _select_next_nodes(self, num: int) -> List[ExperimentNode]:
        """
        Select next nodes to expand using best-first strategy.
        
        Returns nodes with highest combined scores that are pending.
        """
        pending = [n for n in self.nodes.values() if n.status == NodeStatus.PENDING]
        
        # Calculate combined scores
        for node in pending:
            node.combined_score = self._calculate_combined_score(node)
        
        # Sort by combined score (descending)
        pending.sort(key=lambda n: n.combined_score, reverse=True)
        
        return pending[:num]
    
    def _create_child_node(
        self,
        parent: ExperimentNode,
        sub_hypothesis: str
    ) -> ExperimentNode:
        """Create a child node from parent."""
        node_id = self._generate_node_id()
        
        child = ExperimentNode(
            node_id=node_id,
            hypothesis=sub_hypothesis,
            parent_id=parent.node_id,
            status=NodeStatus.PENDING
        )
        
        # Update parent
        parent.children.append(node_id)
        
        # Inherit and adjust scores
        child.confidence = parent.confidence * 0.9  # Slight decay
        child.novelty = max(0.5, parent.novelty + random.uniform(-0.1, 0.2))
        
        self.nodes[node_id] = child
        return child
    
    def _expand_node(self, node: ExperimentNode, context: str = "") -> bool:
        """
        Expand a single node.
        
        Returns True if expansion was successful.
        """
        self.search_stats["nodes_expanded"] += 1
        node.status = NodeStatus.RUNNING
        
        # Plan experiment
        plan = self.experiment_manager.plan_experiment(
            node.hypothesis,
            context=context
        )
        
        node.experiment_type = plan["experiment_type"]
        node.experiment_code = plan["code_template"]
        node.parameters = plan["parameters"]
        
        # Execute experiment
        result = self.experiment_manager.execute(plan)
        node.result = result
        
        if result.success:
            node.status = NodeStatus.SUCCESS
            node.confidence = min(1.0, node.confidence + 0.2)
            self.search_stats["successful_experiments"] += 1
            
            # Generate child hypotheses
            sub_hypotheses = self._generate_sub_hypotheses(node.hypothesis, result)
            for sub in sub_hypotheses:
                self._create_child_node(node, sub)
            
            return True
            
        else:
            # Attempt debugging
            if random.random() < self.debug_prob:
                fixed_code = self.experiment_manager.debug(node, result.error or "")
                if fixed_code:
                    node.experiment_code = fixed_code
                    # Re-execute
                    result = self.experiment_manager.execute(plan)
                    node.result = result
                    if result.success:
                        node.status = NodeStatus.SUCCESS
                        self.search_stats["successful_experiments"] += 1
                        return True
            
            node.status = NodeStatus.FAILED
            self.search_stats["failed_experiments"] += 1
            node.confidence = max(0.0, node.confidence - 0.2)
            
            return False
    
    def _generate_sub_hypotheses(
        self,
        parent_hypothesis: str,
        result: ExperimentResult
    ) -> List[str]:
        """Generate sub-hypotheses based on experiment results."""
        # In production, use LLM to generate
        # For now, return simple variations
        
        variations = [
            f"{parent_hypothesis} - variant A",
            f"{parent_hypothesis} - variant B",
        ]
        
        return variations[:2]
    
    def _should_prune(self, node: ExperimentNode) -> bool:
        """Check if node should be pruned."""
        # Don't prune root node
        if node.parent_id is None:
            return False
        
        # Prune if below confidence threshold
        if node.confidence < self.confidence_threshold:
            return True
        
        # Prune if max depth reached
        if self._get_node_depth(node) >= self.max_depth:
            return True
        
        # Prune if too many failures
        if node.debug_attempts >= node.max_debug_attempts:
            return True
        
        return False
    
    def search(
        self,
        hypothesis: str,
        context: str = "",
        max_time_seconds: float = 3600
    ) -> Dict:
        """
        Execute best-first tree search for hypothesis.
        
        Args:
            hypothesis: Main hypothesis to test
            context: Additional context (literature, prior knowledge)
            max_time_seconds: Maximum search time
            
        Returns:
            Search results with tree visualization
        """
        start_time = time.time()
        
        # Create root node
        root_id = self._generate_node_id()
        root = ExperimentNode(
            node_id=root_id,
            hypothesis=hypothesis,
            status=NodeStatus.PENDING,
            confidence=0.5,
            novelty=0.8
        )
        self.nodes[root_id] = root
        self.root_id = root_id
        
        print(f"\n🌳 Starting tree search for: {hypothesis}")
        print(f"   Max nodes: {self.max_nodes}, Workers: {self.num_workers}")
        
        # Main search loop
        while (
            len(self.nodes) < self.max_nodes and
            time.time() - start_time < max_time_seconds
        ):
            # Check for pending nodes
            pending = [n for n in self.nodes.values() if n.status == NodeStatus.PENDING]
            if not pending:
                print("   No more pending nodes")
                break
            
            # Check if should prune root
            if self._should_prune(root):
                root.status = NodeStatus.ABANDONED
                break
            
            # Select next nodes to expand
            to_expand = self._select_next_nodes(self.num_workers)
            
            print(f"\n   Expanding {len(to_expand)} nodes (total: {len(self.nodes)})")
            
            for node in to_expand:
                if len(self.nodes) >= self.max_nodes:
                    break
                    
                if self._should_prune(node):
                    node.status = NodeStatus.ABANDONED
                    self.search_stats["nodes_pruned"] += 1
                    continue
                
                self._expand_node(node, context)
                
                # Progress update
                success_rate = (
                    self.search_stats["successful_experiments"] / 
                    max(1, self.search_stats["nodes_expanded"])
                )
                print(f"   [{node.node_id}] {node.status.value} "
                      f"(conf={node.confidence:.2f}, novel={node.novelty:.2f})")
        
        # Compile results
        results = {
            "hypothesis": hypothesis,
            "search_time": time.time() - start_time,
            "stats": self.search_stats,
            "total_nodes": len(self.nodes),
            "successful_nodes": len([n for n in self.nodes.values() 
                                    if n.status == NodeStatus.SUCCESS]),
            "failed_nodes": len([n for n in self.nodes.values() 
                                if n.status == NodeStatus.FAILED]),
            "tree": self._export_tree(),
            "best_result": self._get_best_result()
        }
        
        print(f"\n✅ Search complete:")
        print(f"   Nodes: {results['total_nodes']}")
        print(f"   Successful: {results['successful_nodes']}")
        print(f"   Time: {results['search_time']:.1f}s")
        
        return results
    
    def _export_tree(self) -> Dict:
        """Export tree structure for visualization."""
        return {
            node_id: node.to_dict() 
            for node_id, node in self.nodes.items()
        }
    
    def _get_best_result(self) -> Optional[Dict]:
        """Get best experiment result."""
        successful = [
            n for n in self.nodes.values() 
            if n.status == NodeStatus.SUCCESS
        ]
        
        if not successful:
            return None
        
        # Sort by combined score
        successful.sort(key=lambda n: self._calculate_combined_score(n), reverse=True)
        
        best = successful[0]
        return {
            "node_id": best.node_id,
            "hypothesis": best.hypothesis,
            "confidence": best.confidence,
            "novelty": best.novelty,
            "score": self._calculate_combined_score(best),
            "result": best.result.__dict__ if best.result else None
        }
    
    def export_tree_html(self, output_path: str = "tree_viz.html"):
        """Export tree visualization as HTML."""
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>ARP v5 Tree Search Visualization</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .node { padding: 10px; margin: 5px; border-radius: 5px; display: inline-block; }
        .pending { background: #f0f0f0; border: 1px solid #ccc; }
        .running { background: #fff3cd; border: 1px solid #ffc107; }
        .success { background: #d4edda; border: 1px solid #28a745; }
        .failed { background: #f8d7da; border: 1px solid #dc3545; }
        .abandoned { background: #e2e3e5; border: 1px solid #6c757d; }
        table { border-collapse: collapse; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background: #f8f9fa; }
    </style>
</head>
<body>
    <h1>ARP v5 Tree Search Visualization</h1>
    <h2>Hypothesis: {hypothesis}</h2>
    
    <h3>Statistics</h3>
    <ul>
        <li>Total Nodes: {total_nodes}</li>
        <li>Successful: {successful}</li>
        <li>Failed: {failed}</li>
        <li>Search Time: {search_time:.1f}s</li>
    </ul>
    
    <h3>Tree Nodes</h3>
    <table>
        <tr>
            <th>Node ID</th>
            <th>Hypothesis</th>
            <th>Status</th>
            <th>Confidence</th>
            <th>Novelty</th>
            <th>Score</th>
        </tr>
        {node_rows}
    </table>
</body>
</html>
"""
        
        node_rows = []
        for node in self.nodes.values():
            score = self._calculate_combined_score(node)
            node_rows.append(f"""
        <tr>
            <td>{node.node_id}</td>
            <td>{node.hypothesis[:50]}...</td>
            <td><span class="node {node.status.value}">{node.status.value}</span></td>
            <td>{node.confidence:.2f}</td>
            <td>{node.novelty:.2f}</td>
            <td>{score:.3f}</td>
        </tr>
            """)
        
        successful = len([n for n in self.nodes.values() if n.status == NodeStatus.SUCCESS])
        failed = len([n for n in self.nodes.values() if n.status == NodeStatus.FAILED])
        
        html = html.format(
            hypothesis=self.nodes[self.root_id].hypothesis if self.root_id else "Unknown",
            total_nodes=len(self.nodes),
            successful=successful,
            failed=failed,
            search_time=time.time(),
            node_rows="".join(node_rows)
        )
        
        Path(output_path).write_text(html)
        print(f"📊 Tree visualization saved to: {output_path}")


# ─── CLI Demo ────────────────────────────────────────────────────────────────

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="ARP v5 - Enhanced Tree Search")
    parser.add_argument("hypothesis", help="Hypothesis to test")
    parser.add_argument("--workers", type=int, default=3, help="Parallel workers")
    parser.add_argument("--max-nodes", type=int, default=21, help="Max nodes")
    parser.add_argument("--confidence", type=float, default=0.7, help="Confidence threshold")
    
    args = parser.parse_args()
    
    search = EnhancedTreeSearch(
        num_workers=args.workers,
        max_nodes=args.max_nodes,
        confidence_threshold=args.confidence
    )
    
    results = search.search(args.hypothesis, max_time_seconds=60)
    
    print("\n" + "="*60)
    print("RESULTS")
    print("="*60)
    print(json.dumps(results, indent=2, default=str))
    
    # Export visualization
    search.export_tree_html()


if __name__ == "__main__":
    main()
