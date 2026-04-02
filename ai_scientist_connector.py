#!/usr/bin/env python3
"""
ARP v5 — AI Scientist Connector

Bridges ARP v4's reasoning infrastructure with AI Scientist-v2's
autonomous experiment and paper generation pipeline.

Usage:
    from ai_scientist_connector import AIScientistConnector
    connector = AIScientistConnector()
    result = connector.run_full_pipeline(topic="SIRT3 mitophagy")
"""

import json
import subprocess
import sys
import os
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Dict, List
from datetime import datetime

# Paths
ARP_V5_DIR = Path(__file__).parent.parent
AI_SCIENTIST_DIR = ARP_V5_DIR / "ai_scientist"
SYS_PATH_INSERT = str(ARP_V5_DIR)


@dataclass
class ARP5Config:
    """Configuration for ARP v5 pipeline."""
    # Models
    model_writeup: str = "gpt-4o-2024-11-20"
    model_citation: str = "gpt-4o-2024-11-20"
    model_review: str = "gpt-4o-2024-11-20"
    model_experiment: str = "claude-3-5-sonnet-20240620"
    model_agg_plots: str = "o3-mini-2025-01-31"
    
    # AI Scientist settings
    num_cite_rounds: int = 20
    num_seeds: int = 3
    max_num_ideas: int = 10
    
    # Paths
    ideas_dir: Path = AI_SCIENTIST_DIR / "ideas"
    output_dir: Path = ARP_V5_DIR / "output"
    
    # API Keys (from environment)
    openai_key: str = ""
    gemini_key: str = ""
    runpod_key: str = ""
    s2_key: str = ""


class AIScientistConnector:
    """
    Connects ARP v4 reasoning with AI Scientist-v2.
    
    Pipeline:
    1. Generate ideas (ARP reasoning or AI Scientist ideation)
    2. Run agentic tree search experiments
    3. Generate paper writeup
    4. Self-review
    5. Output PDF
    """
    
    def __init__(self, config: Optional[ARP5Config] = None):
        self.config = config or ARP5Config()
        self._load_api_keys()
        self._setup_environment()
        
    def _load_api_keys(self):
        """Load API keys from environment."""
        import os
        self.config.openai_key = os.environ.get("OPENAI_API_KEY", "")
        self.config.gemini_key = os.environ.get("GEMINI_API_KEY", "")
        self.config.runpod_key = os.environ.get("RUNPOD_API_KEY", "")
        self.config.s2_key = os.environ.get("S2_API_KEY", "")
        
    def _setup_environment(self):
        """Setup environment variables for subprocess calls."""
        self.env = os.environ.copy()
        if self.config.openai_key:
            self.env["OPENAI_API_KEY"] = self.config.openai_key
        if self.config.gemini_key:
            self.env["GEMINI_API_KEY"] = self.config.gemini_key
        if self.config.s2_key:
            self.env["S2_API_KEY"] = self.config.s2_key
            
    def generate_ideas(
        self,
        topic: str,
        topic_file: Optional[Path] = None,
        num_ideas: int = 10
    ) -> Path:
        """
        Generate research ideas using AI Scientist's ideation module.
        
        Args:
            topic: Research topic description
            topic_file: Optional pre-created topic file
            num_ideas: Number of ideas to generate
            
        Returns:
            Path to generated ideas JSON file
        """
        print(f"\n{'='*60}")
        print(f"  💡 ARP v5: Generating Ideas")
        print(f"{'='*60}")
        
        # Create topic file if not provided
        if topic_file is None:
            topic_file = self._create_topic_file(topic)
        
        # Run ideation
        cmd = [
            sys.executable,
            str(AI_SCIENTIST_DIR / "perform_ideation_temp_free.py"),
            "--workshop-file", str(topic_file),
            "--model", "gpt-4o-2024-11-20",
            "--max-num-generations", str(num_ideas),
            "--num-reflections", "5"
        ]
        
        print(f"Running: {' '.join(cmd)}")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=self.env,
            cwd=str(AI_SCIENTIST_DIR)
        )
        
        if result.returncode != 0:
            print(f"⚠️  Ideation warning: {result.stderr}")
        else:
            print(f"✅ Ideation output: {result.stdout[-500:]}")
        
        # Output JSON path (same name as topic file, different ext)
        json_path = topic_file.with_suffix(".json")
        return json_path
        
    def _create_topic_file(self, topic: str) -> Path:
        """Create a topic description file for ideation."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c if c.isalnum() else "_" for c in topic[:30])
        
        topic_file = self.config.ideas_dir / f"{safe_topic}_{timestamp}.md"
        topic_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Create structured topic file
        content = f"""# Research Topic: {topic}

## Title
Exploring {topic}: Novel Approaches and Mechanisms

## Keywords
machine learning, deep learning, neural networks, optimization, AI

## TL;DR
This research explores novel approaches to {topic}, focusing on
understanding underlying mechanisms and developing improved methods.

## Abstract
We investigate {topic} through a combination of theoretical analysis
and empirical experimentation. Our approach builds on recent advances
in machine learning and aims to discover new insights that can advance
the field. We propose a novel method that addresses key limitations
in existing approaches.
"""
        topic_file.write_text(content)
        print(f"Created topic file: {topic_file}")
        return topic_file
        
    def run_experiments(
        self,
        ideas_json: Path,
        load_code: bool = True
    ) -> Dict:
        """
        Run agentic tree search experiments on generated ideas.
        
        Args:
            ideas_json: Path to ideas JSON file
            load_code: Whether to initialize with existing code
            
        Returns:
            Dictionary with experiment results
        """
        print(f"\n{'='*60}")
        print(f"  🧪 ARP v5: Running Experiments (Agentic Tree Search)")
        print(f"{'='*60}")
        
        # Check for RunPod GPU (optional)
        if not self.config.runpod_key:
            print("⚠️  RUNPOD_API_KEY not set. Running on local GPU/CPU.")
            print("    Note: AI Scientist requires significant GPU memory.")
        
        # Build command
        cmd = [
            sys.executable,
            str(AI_SCIENTIST_DIR.parent / "launch_scientist_bfts.py"),
            "--load_ideas", str(ideas_json),
            "--model_writeup", self.config.model_writeup,
            "--model_citation", self.config.model_citation,
            "--model_review", self.config.model_review,
            "--num_cite_rounds", str(self.config.num_cite_rounds),
        ]
        
        if load_code:
            cmd.append("--load_code")
            cmd.append("--add_dataset_ref")
            
        print(f"Running: {' '.join(cmd)}")
        print(f"⚠️  This may take several hours...")
        
        # Note: This is blocking. For production, use async/external execution.
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=self.env,
            cwd=str(AI_SCIENTIST_DIR.parent)
        )
        
        return {
            "returncode": result.returncode,
            "stdout": result.stdout[-3000:] if result.stdout else "",
            "stderr": result.stderr[-1000:] if result.stderr else "",
        }
        
    def run_full_pipeline(
        self,
        topic: str,
        run_experiments: bool = True,
        num_ideas: int = 5
    ) -> Dict:
        """
        Run the complete ARP v5 → AI Scientist pipeline.
        
        Args:
            topic: Research topic
            run_experiments: Whether to run experiments (slow)
            num_ideas: Number of ideas to generate
            
        Returns:
            Pipeline results with paths to outputs
        """
        print(f"\n{'='*60}")
        print(f"  🚀 ARP v5 Full Pipeline")
        print(f"  Topic: {topic}")
        print(f"{'='*60}")
        
        results = {
            "topic": topic,
            "timestamp": datetime.now().isoformat(),
            "ideas_file": None,
            "experiments": None,
            "papers": [],
            "status": "running"
        }
        
        # Step 1: Generate Ideas
        ideas_file = self.generate_ideas(topic, num_ideas=num_ideas)
        results["ideas_file"] = str(ideas_file)
        
        if not ideas_file.exists():
            print("❌ Failed to generate ideas")
            results["status"] = "failed"
            return results
            
        print(f"✅ Ideas generated: {ideas_file}")
        
        # Step 2: Run Experiments (optional - very slow)
        if run_experiments:
            exp_results = self.run_experiments(ideas_file)
            results["experiments"] = exp_results
            
            if exp_results["returncode"] != 0:
                print(f"⚠️  Experiment warnings: {exp_results['stderr']}")
        else:
            print("⏭️  Skipping experiments (use run_experiments() separately)")
            
        results["status"] = "complete"
        return results
        
    def find_latest_paper(self, topic_hint: str = "") -> Optional[Path]:
        """Find the most recently generated paper."""
        papers_dir = self.config.output_dir / "papers"
        if not papers_dir.exists():
            return None
            
        pdfs = list(papers_dir.glob("*.pdf"))
        if not pdfs:
            return None
            
        # Sort by modification time
        latest = max(pdfs, key=lambda p: p.stat().st_mtime)
        return latest


# ─── CLI Entry Point ─────────────────────────────────────────────────────────

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="ARP v5 - AI Scientist Connector")
    parser.add_argument("--topic", required=True, help="Research topic")
    parser.add_argument("--ideas-only", action="store_true", help="Only generate ideas")
    parser.add_argument("--num-ideas", type=int, default=5, help="Number of ideas to generate")
    parser.add_argument("--model-writeup", default="gpt-4o-2024-11-20")
    parser.add_argument("--model-experiment", default="claude-3-5-sonnet-20240620")
    
    args = parser.parse_args()
    
    connector = AIScientistConnector()
    
    if args.ideas_only:
        ideas_file = connector.generate_ideas(args.topic, num_ideas=args.num_ideas)
        print(f"\n✅ Ideas saved to: {ideas_file}")
    else:
        results = connector.run_full_pipeline(
            args.topic,
            run_experiments=False,  # Default: just ideas for quick start
            num_ideas=args.num_ideas
        )
        print(f"\n📊 Results: {json.dumps(results, indent=2)}")


if __name__ == "__main__":
    main()
