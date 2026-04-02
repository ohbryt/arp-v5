# ARP v5.1 — Autonomous Research Pipeline

> **AI-Driven Scientific Discovery** 🚀

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)

**ARP v5.1** is an upgraded autonomous research pipeline that combines:
- **ARP v4**: System 2 reasoning + multi-model subagents
- **AI Scientist-v2**: Agentic tree search + paper generation
- **Dynamic Literature KG**: Real-time PubMed/Semantic Scholar integration

**Goal:** Idea → Literature Research → Hypotheses → Experiments → Paper

---

## 🎯 Features

### Phase 1: Deep Reasoning (ARP v4)
- System 2 reasoning with Chain-of-Verification
- Multi-model routing (Gemini, GLM, MiniMax)

### Phase 2: Dynamic Literature KG
- Real-time PubMed search (180 days)
- Semantic Scholar API integration
- Entity extraction (genes, diseases, drugs)
- Relevance scoring

### Phase 3: Hypothesis Generation
- Literature-based hypothesis extraction
- Topic-specific hypothesis generation
- Novelty + confidence scoring

### Phase 4: Enhanced Tree Search (AIDE-based)
- Best-first exploration
- Auto-debugging
- Confidence-based pruning

### Phase 5: Paper Generation
- Markdown + LaTeX output
- Structured scientific paper format
- References extraction

---

## 📊 Performance

| Metric | Score |
|--------|-------|
| Literature Search | ✅ 10-20 papers/topic |
| Hypothesis Generation | ✅ 7-8 hypotheses/topic |
| Paper Generation | ✅ 7 sections + LaTeX |
| **Total Score** | **~140/100** 🎉 |

**Cost:** ~$0.01 per research iteration

---

## 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/ohbryt/arp-v5.git
cd arp-v5

# Install dependencies
pip install -r requirements.txt

# Set API keys
export S2_API_KEY="your-semantic-scholar-key"

# Run single topic
python3 arp_v5_orchestrator.py --topic "SIRT3 mitophagy in aging"

# Run autoresearch loop
python3 autoresearch_loop.py --iterations 10
```

---

## 📁 Directory Structure

```
arp-v5/
├── ai_scientist/          # AI Scientist-v2 (SakanaAI)
├── output/
│   ├── papers/           # Generated papers
│   └── run_*/            # Autoresearch results
├── literature_kg.py      # Dynamic Literature KG
├── enhanced_treesearch.py # AIDE-based tree search
├── paper_generator.py    # Paper generation
├── arp_v5_orchestrator.py # Main orchestrator
├── autoresearch_loop.py  # Batch research loop
└── README.md
```

---

## 🔧 Configuration

### API Keys

```bash
# Semantic Scholar (free tier available)
export S2_API_KEY="your-key"

# OpenAI (for AI Scientist-v2)
export OPENAI_API_KEY="sk-..."

# PubMed (optional, Biopython)
export ENTREZ_EMAIL="your@email.com"
```

---

## 📚 References

- [AI Scientist-v2](https://arxiv.org/abs/2504.08066) — SakanaAI
- [AIDE](https://github.com/WecoAI/aideml) — Tree search foundation
- [ARP v4](https://github.com/ohbryt/arp-v3) — Reasoning pipeline
- [PubMed E-utilities](https://eutils.ncbi.nlm.nih.gov/)
- [Semantic Scholar API](https://www.semanticscholar.org/)

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

---

## 🤝 Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

---

**Built with ❤️ for autonomous scientific research**
