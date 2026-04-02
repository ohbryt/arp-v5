# ARP v5 — Upgraded Architecture

**Date:** 2026-04-02  
**Version:** 5.1.0  
**Based on:** AI Scientist-v2 + Agents for Science community + ARP v4

---

## 🎯 Key Upgrades from AI Scientist-v2

### 1. Dynamic PubMed KG Integration ⭐
**Problem:** LLMs miss post-training knowledge  
**Solution:** Real-time literature retrieval (180 days)

```python
class DynamicLiteratureKG:
    """Real-time knowledge updates with PubMed/PMC integration."""
    
    def fetch_recent_papers(self, query: str, days_back: int = 180):
        """Fetch papers from last 180 days."""
        # PubMed E-utilities API
        # Semantic Scholar API
        
    def update_knowledge(self, new_papers: List[Dict], threshold: float = 0.7):
        """Integrate new papers into knowledge graph."""
```

### 2. Enhanced Tree Search (AIDE-based) ⭐⭐
**Improvement:** Best-First Tree Search with better exploration

```python
class EnhancedTreeSearch:
    """AIDE-based tree search with ARP characteristics."""
    
    # From AI Scientist-v2
    num_workers: int = 3  # Parallel exploration paths
    max_nodes: int = 21    # Max nodes to explore
    max_debug_depth: int = 5
    
    # ARP additions
    confidence_threshold: float = 0.7
    novelty_bonus: float = 0.2
```

### 3. Agentic RAG Pipeline ⭐⭐⭐
**New:** Full retrieval-augmented research pipeline

```
Query → Literature Search → KG Enhancement → Hypothesis → Experiment
                              ↑
                    Dynamic PubMed KG (180 days)
```

### 4. Self-Review Loop (from AI Scientist-v2)
**Already in ARP v4:** Chain-of-Verification  
**Enhancement:** Add paper-quality reviewer agent

```python
class PaperReviewer:
    """AI Scientist-v2 style paper reviewer."""
    
    def review(self, paper_draft: str) -> dict:
        """Evaluate paper quality."""
        # Novelty, clarity, methodology, references
```

### 5. Multi-Model Cost Optimization ⭐
**Strategy:** Route tasks to cheapest capable model

| Task | Model | Cost |
|------|-------|------|
| Literature search | Semantic Scholar | Free |
| Hypothesis generation | GPT-4o / Claude | $1-2 |
| Coding/Experiments | Claude 3.5 Sonnet | $15-20 |
| Writing | GPT-4o-mini | $0.50 |
| Review | Gemini Flash | $0.10 |

---

## 🔄 Upgraded Pipeline

```
┌──────────────────────────────────────────────────────────────────┐
│                      ARP v5.1 Pipeline                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐     ┌──────────────────┐     ┌───────────────┐   │
│  │   Topic     │────▶│  ARP v4         │────▶│ Dynamic      │   │
│  │   Input     │     │  Reasoning      │     │ PubMed KG    │   │
│  └─────────────┘     └──────────────────┘     └───────┬───────┘   │
│                                                       │           │
│                                                       ▼           │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              Hypothesis Generation (Multi-Agent)            │  │
│  │  • ARP v4 SubAgents (Gemini, GLM-5, Nemotron)               │  │
│  │  • AI Scientist-v2 Ideation                                 │  │
│  │  • Novelty scoring via Semantic Scholar                     │  │
│  └─────────────────────────────────────────────────────────────┘  │
│                              │                                     │
│                              ▼                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              Enhanced Tree Search (AIDE-based)              │  │
│  │  • Parallel exploration (num_workers=3)                      │  │
│  │  • Experiment Manager Agent                                  │  │
│  │  • Auto-debugging                                            │  │
│  │  • Confidence + novelty scoring                              │  │
│  └─────────────────────────────────────────────────────────────┘  │
│                              │                                     │
│                              ▼                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              Paper Generation + Review                       │  │
│  │  • LaTeX paper (ICLR/ICML style)                             │  │
│  │  • Self-review agent                                         │  │
│  │  • Citation verification (Dynamic KG)                        │  │
│  └─────────────────────────────────────────────────────────────┘  │
│                              │                                     │
│                              ▼                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              Output                                           │  │
│  │  • Paper PDF + Code + Results + Review                       │  │
│  └─────────────────────────────────────────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 📦 New Components to Implement

### 1. `literature_kg.py` — Dynamic PubMed KG
```python
class DynamicPubMedKG:
    """Real-time literature knowledge graph."""
    
    def __init__(self, api_keys: dict):
        self.pubmed_client = PubMedClient()
        self.s2_client = SemanticScholarClient()
        self.kg = KnowledgeGraph()
        
    def search_and_integrate(self, query: str, days_back: int = 180):
        """Search recent papers and update KG."""
        
    def get_context(self, query: str) -> str:
        """Get relevant KG context for query."""
```

### 2. `enhanced_treesearch.py` — AIDE + ARP
```python
class EnhancedTreeSearch:
    """AIDE-based tree search with ARP enhancements."""
    
    def __init__(
        self,
        num_workers: int = 3,
        max_nodes: int = 21,
        confidence_threshold: float = 0.7,
        novelty_bonus: float = 0.2
    ):
        ...
        
    def search(self, hypothesis: str) -> SearchResult:
        """Execute tree search for hypothesis."""
```

### 3. `hypothesis_generator.py` — Multi-Agent
```python
class HypothesisGenerator:
    """Generate hypotheses using multiple agents."""
    
    def generate(
        self,
        topic: str,
        num_ideas: int = 5,
        use_kg: bool = True
    ) -> List[Hypothesis]:
        """Generate hypotheses with KG grounding."""
```

### 4. `paper_review_agent.py` — Self-Review
```python
class PaperReviewAgent:
    """Review generated papers for quality."""
    
    def review(self, paper_path: str) -> ReviewResult:
        """Evaluate paper novelty, clarity, methodology."""
```

---

## 🚀 Implementation Plan

### Phase 1: Core (Day 1-2)
- [ ] Implement `literature_kg.py`
- [ ] Connect to existing arp_v5_orchestrator
- [ ] Test with sample topic

### Phase 2: Search (Day 3-4)
- [ ] Implement `enhanced_treesearch.py`
- [ ] Integrate with AI Scientist-v2
- [ ] Add novelty scoring

### Phase 3: Quality (Day 5-6)
- [ ] Implement `hypothesis_generator.py`
- [ ] Add `paper_review_agent.py`
- [ ] End-to-end test

### Phase 4: Optimize (Day 7+)
- [ ] Cost tracking
- [ ] Model routing optimization
- [ ] Benchmark evaluation

---

## 📊 Expected Improvements

| Metric | v5.0 | v5.1 Target |
|--------|------|-------------|
| Novelty score | ? | +20% |
| Citation accuracy | ? | >95% |
| Cost per paper | ~$25 | <$20 |
| Time per paper | ~4h | <3h |
| Success rate | ? | >70% |

---

## 🔗 References

1. [AI Scientist-v2](https://arxiv.org/abs/2504.08066) — SakanaAI
2. [Agents for Science](https://agents4science.github.io/) — Community
3. [AIDE](https://github.com/WecoAI/aideml) — Tree search foundation
4. [PubMed E-utilities](https://eutils.ncbi.nlm.nih.gov/) — Literature API
5. [Semantic Scholar](https://www.semanticscholar.org/) — Paper search
