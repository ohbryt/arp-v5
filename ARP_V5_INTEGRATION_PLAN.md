# ARP v5 — AI Scientist-v2 Integration Plan

**Date:** 2026-04-01  
**Version:** v5.0.0 (Draft)  
**Based on:** ARP v4 + SakanaAI/AI-Scientist-v2

---

## 🎯 Vision

ARP v5 = ARP v4's reasoning + multi-agent infrastructure + **AI Scientist-v2's agentic experiment execution**

**ARP v4 strength:** Reasoning, knowledge graphs, multi-model routing  
**AI Scientist-v2 strength:** Autonomous experiment execution, paper generation, tree search

**Together:** A complete "Idea → Research → Paper" autonomous research pipeline

---

## 📊 Current State Analysis

### ARP v4 Components
| Module | Status | Purpose |
|--------|--------|---------|
| `reasoning.py` | ✅ Active | System 2 reasoning + CoV |
| `subagent.py` | ✅ Active | Multi-model orchestration |
| `gpu_runtime.py` | ✅ Active | RunPod GPU management |
| `run_aiscientist.py` | ⚠️ Basic | Wrapper (not fully integrated) |
| DynamicPubMedKG | 📋 Planned | Real-time literature |

### AI Scientist-v2 Components
| Module | Purpose | Integration Target |
|--------|---------|-------------------|
| `perform_ideation_temp_free.py` | Hypothesis generation | ARP's idea expansion |
| `launch_scientist_bfts.py` | Agentic tree search experiments | **NEW in v5** |
| Paper writeup + review | Auto paper generation | ARP's output layer |
| AIDE-based tree search | Experiment management | **NEW in v5** |

---

## 🚀 ARP v5 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        ARP v5 Pipeline                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌─────────────────┐    ┌───────────────┐  │
│  │   ARP v4     │    │  AI Scientist   │    │    Output     │  │
│  │  Reasoning   │───▶│   v2 Engine     │───▶│   Layer       │  │
│  │  (System 2)  │    │                 │    │               │  │
│  └──────────────┘    │  ┌─────────────┐ │    │  • Paper PDF  │  │
│         │           │  │ Tree Search  │ │    │  • Code       │  │
│         │           │  │ (AIDE-based) │ │    │  • Results    │  │
│         ▼           │  └─────────────┘ │    │  • Review     │  │
│  ┌──────────────┐    │        │        │    └───────────────┘  │
│  │ Dynamic      │    │        ▼        │                       │
│  │ PubMed KG    │◀───┤  ┌────────────┐ │                       │
│  │ (180 days)   │    │  │ Experiment │ │                       │
│  └──────────────┘    │  │ Manager    │ │                       │
│                      │  └────────────┘ │                       │
│                      └─────────────────┘                       │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Multi-Model SubAgent Layer                   │  │
│  │  • Gemini Flash Lite (fast)  • Nemotron (free)           │  │
│  │  • GLM-5 (cheap)             • Stepfun (free)             │  │
│  │  • Claude-via-Bedrock (best for reasoning)               │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔧 Integration Details

### 1. Keep from ARP v4
- ✅ `reasoning.py` — System 2 reasoning stays as pre-processor
- ✅ `subagent.py` — Multi-model routing for cost optimization
- ✅ `gpu_runtime.py` — RunPod GPU management
- ✅ DynamicPubMedKG concepts — Literature grounding

### 2. Add from AI Scientist-v2
- **Agentic Tree Search (AIDE-based)** — Core experiment executor
- **Idea Generator** — Hypothesis generation from topic
- **Paper Writer** — Automated LaTeX paper generation
- **Reviewer Agent** — Self-review for quality control

### 3. New v5 Components

```
arp-v5/
├── integration/
│   ├── ai_scientist_connector.py  # Bridge ARP ↔ AI Scientist
│   ├── tree_search_executor.py     # AIDE-based experiment runner
│   └── paper_pipeline.py           # Writeup + review pipeline
├── arp_v5_orchestrator.py          # Main entry point
├── prompts/
│   ├── idea_generator.md           # ARP-style prompts
│   └── reviewer_prompts.md
└── output/
    └── papers/                     # Generated papers
```

---

## 📋 Implementation Roadmap

### Phase 1: Foundation (Week 1-2)
- [ ] Clone AI Scientist-v2 repo into arp-v5/
- [ ] Create `ai_scientist_connector.py` wrapper
- [ ] Test basic ideation → experiment pipeline
- [ ] Verify GPU runtime works with AI Scientist

### Phase 2: Integration (Week 3-4)
- [ ] Connect ARP v4 reasoning as pre-processor
- [ ] Integrate DynamicPubMedKG for literature search
- [ ] Route experiments through subagent orchestrator
- [ ] Add multi-model support (Claude, Gemini, GPT-4o)

### Phase 3: Automation (Week 5-6)
- [ ] End-to-end pipeline: Topic → Paper PDF
- [ ] Self-review loop integration
- [ ] Result validation layer
- [ ] Paper formatting improvements

### Phase 4: Polish (Week 7-8)
- [ ] Error handling + retry logic
- [ ] Cost tracking per experiment
- [ ] Output quality benchmarks
- [ ] Documentation

---

## 💰 Cost Estimation (per experiment)

| Component | Model | Cost |
|-----------|-------|------|
| Reasoning (pre-process) | Gemini Flash Lite | ~$0.001 |
| Literature search | Semantic Scholar | Free |
| Ideation | GPT-4o / Claude | ~$1-2 |
| Experiment (tree search) | Claude 3.5 Sonnet | ~$15-20 |
| Paper writeup | GPT-4o / o1-preview | ~$3-5 |
| Review | GPT-4o | ~$1 |
| **Total** | | **~$20-30/run** |

---

## 🔀 Model Routing Strategy

```python
# ARP v5 routing
def route_task(task: str, context: dict) -> str:
    if "hypothesis" in task or "idea" in task:
        return "gpt-4o-2024-11-20"  # Best for creative generation
    
    elif "experiment" in task or "code" in task:
        return "claude-3-5-sonnet-20240620"  # Best for coding
    
    elif "reason" in task or "analyze" in task:
        return "gemini-3.1-pro-preview"  # Deep reasoning
    
    elif "review" in task or "critique" in task:
        return "gpt-4o-2024-11-20"  # Balanced evaluation
    
    else:
        return "gemini-3.1-flash-lite-preview"  # Fast + cheap
```

---

## 🎯 Success Metrics

1. **End-to-end success rate:** >60% (topic → valid paper)
2. **Paper acceptance rate:** Target: ICML/ICLR workshop level
3. **Cost per paper:** <$30
4. **Time per paper:** <4 hours
5. **Citation accuracy:** >95% (no hallucinated refs)

---

## ⚠️ Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| CUDA OOM on large models | Suggest smaller models in prompts |
| Rate limits on APIs | Use subagent rotation |
| AI Scientist success rate | Combine with ARP's verification |
| Cost overruns | Hard budget limits per experiment |

---

## 📦 Dependencies

```bash
# Required for AI Scientist-v2
conda create -n ai_scientist python=3.11
conda install pytorch torchvision torchaudio pytorch-cuda=12.4 -c pytorch -c nvidia
conda install anaconda::poppler
conda install conda-forge::chktex
pip install -r requirements.txt

# API Keys needed
export OPENAI_API_KEY="sk-..."
export GEMINI_API_KEY="..."
export RUNPOD_API_KEY="..."
export S2_API_KEY="..."  # Optional, for Semantic Scholar
```

---

## 🚀 Quick Start (Target)

```bash
# After implementation
cd arp-v5
python arp_v5_orchestrator.py \
  --topic "SIRT3 mitophagy in aging" \
  --model_writeup gpt-4o-2024-11-20 \
  --model_experiment claude-3-5-sonnet \
  --max_budget 30

# Output: papers/sirt3_mitophagy_aging_[timestamp].pdf
```

---

## 📝 TODO

- [ ] Create arp-v5 directory structure
- [ ] Clone + setup AI Scientist-v2
- [ ] Build `ai_scientist_connector.py`
- [ ] Create `arp_v5_orchestrator.py`
- [ ] Test with sample topic
- [ ] Benchmark success rate
- [ ] Optimize costs
