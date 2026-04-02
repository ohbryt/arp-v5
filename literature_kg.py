#!/usr/bin/env python3
"""
ARP v5.1 — Dynamic Literature Knowledge Graph

Real-time literature integration via PubMed/PMC and Semantic Scholar.
Keeps research pipeline up-to-date with latest findings.

Usage:
    from literature_kg import DynamicLiteratureKG
    kg = DynamicLiteratureKG()
    context = kg.get_context("SIRT3 mitophagy", days_back=180)
"""

import json
import time
import re
from typing import List, Dict, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# Optional: PubMed API
try:
    from Bio import Entrez
    PUBMED_AVAILABLE = True
except ImportError:
    PUBMED_AVAILABLE = False

# Optional: Semantic Scholar
try:
    import requests
    S2_AVAILABLE = True
except ImportError:
    S2_AVAILABLE = False


@dataclass
class Paper:
    """A research paper with metadata."""
    pmid: str
    title: str
    abstract: str
    authors: List[str]
    journal: str
    year: int
    doi: str
    keywords: List[str]
    citations: int = 0
    relevance_score: float = 0.0
    
    def to_dict(self) -> dict:
        return {
            "pmid": self.pmid,
            "title": self.title,
            "abstract": self.abstract,
            "authors": self.authors,
            "journal": self.journal,
            "year": self.year,
            "doi": self.doi,
            "keywords": self.keywords,
            "citations": self.citations,
            "relevance_score": self.relevance_score
        }


@dataclass
class KnowledgeGraph:
    """Simple knowledge graph for paper connections."""
    papers: Dict[str, Paper] = field(default_factory=dict)
    edges: Dict[str, Set[str]] = field(default_factory=lambda: defaultdict(set))
    entities: Dict[str, Set[str]] = field(default_factory=lambda: defaultdict(set))
    
    def add_paper(self, paper: Paper):
        """Add paper to graph."""
        self.papers[paper.pmid] = paper
        
    def add_edge(self, pmid1: str, pmid2: str, relation: str = "cites"):
        """Add connection between papers."""
        self.edges[pmid1].add(pmid2)
        
    def add_entity(self, entity_type: str, entity: str, pmid: str):
        """Link entity (gene, disease, drug) to paper."""
        self.entities[entity_type].add(entity)
        if entity not in self.entity_papers:
            self.entity_papers[entity] = set()
        self.entity_papers[entity].add(pmid)
    
    entity_papers: Dict[str, Set[str]] = field(default_factory=lambda: defaultdict(set))


class DynamicLiteratureKG:
    """
    Dynamic Literature Knowledge Graph.
    
    Integrates with:
    - PubMed (via Biopython/Entrez)
    - Semantic Scholar (via REST API)
    - Local cache
    
    Features:
    - Real-time paper search (180 days)
    - Entity extraction (genes, diseases, drugs)
    - Relevance scoring
    - Citation network
    """
    
    def __init__(
        self,
        email: str = "research@example.com",
        s2_api_key: str = "",
        cache_dir: Optional[Path] = None
    ):
        self.email = email
        self.s2_api_key = s2_api_key
        self.cache_dir = cache_dir or Path("./cache/literature_kg")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.kg = KnowledgeGraph()
        self.search_history: List[dict] = []
        
    def _safe_get(self, d, *keys, default=None):
        """Safe dict access helper for Biopython compatibility."""
        for k in keys:
            if isinstance(d, dict):
                d = d.get(k, default)
            else:
                return default
        return d
    
    def _safe_str(self, s):
        """Safe string conversion."""
        if s is None:
            return ""
        return str(s) if not isinstance(s, str) else s
    
    def _load_cache(self, query_hash: str) -> Optional[List[Paper]]:
        """Load cached search results."""
        cache_file = self.cache_dir / f"{query_hash}.json"
        if cache_file.exists():
            try:
                data = json.loads(cache_file.read_text())
                return [Paper(**p) for p in data]
            except:
                return None
        return None
    
    def _save_cache(self, query_hash: str, papers: List[Paper]):
        """Cache search results."""
        cache_file = self.cache_dir / f"{query_hash}.json"
        data = [p.to_dict() for p in papers]
        cache_file.write_text(json.dumps(data, indent=2))
        
    def search_pubmed(
        self,
        query: str,
        days_back: int = 180,
        max_results: int = 50
    ) -> List[Paper]:
        """Search PubMed for recent papers."""
        if not PUBMED_AVAILABLE:
            print("⚠️  PubMed (Biopython) not available")
            return []
            
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # Format dates for Entrez
        format_date = lambda d: d.strftime("%Y/%m/%d")
        
        try:
            Entrez.email = self.email
            
            search_term = f"{query} AND ({format_date(start_date)}[DP]:{format_date(end_date)}[DP])"
            
            handle = Entrez.esearch(
                db="pubmed",
                term=search_term,
                retmax=max_results,
                sort="relevance"
            )
            results = Entrez.read(handle)
            handle.close()
            
            ids = self._safe_get(results, "IdList", default=[])
            
            if not ids:
                return []
                
            # Fetch details
            handle = Entrez.efetch(db="pubmed", id=ids, rettype="abstract")
            records = Entrez.read(handle)
            handle.close()
            
            papers = []
            articles = records if isinstance(records, list) else self._safe_get(records, "PubmedArticle", default=[])
            
            for rec in articles:
                medline = self._safe_get(rec, "MedlineCitation", default={})
                article = self._safe_get(medline, "Article", default={})
                
                pmid = self._safe_str(self._safe_get(medline, "PMID", default=""))
                title = self._safe_str(self._safe_get(article, "ArticleTitle", default=""))
                
                abstract_data = self._safe_get(article, "Abstract", default={})
                abstract_texts = self._safe_get(abstract_data, "AbstractText", default=[])
                abstract_text = ""
                if isinstance(abstract_texts, list) and abstract_texts:
                    abstract_text = self._safe_str(abstract_texts[0])
                elif abstract_texts:
                    abstract_text = self._safe_str(abstract_texts)
                
                author_list = self._safe_get(article, "AuthorList", default=[])
                authors = []
                for a in author_list:
                    if isinstance(a, dict):
                        last = self._safe_str(self._safe_get(a, "LastName", default=""))
                        first = self._safe_str(self._safe_get(a, "ForeName", default=""))
                        name = f"{last} {first}".strip()
                        if name:
                            authors.append(name)
                    else:
                        authors.append(self._safe_str(a))
                
                journal = self._safe_str(self._safe_get(article, "Journal", "Title", default=""))
                
                pub_date = self._safe_get(article, "Journal", "JournalIssue", "PubDate", default={})
                year = 2024
                year_val = self._safe_get(pub_date, "Year", default="2024")
                try:
                    year = int(year_val)
                except:
                    year = 2024
                
                keyword_list = self._safe_get(article, "KeywordList", default=[[]])
                keywords = []
                if isinstance(keyword_list, list) and keyword_list:
                    for kw in keyword_list[0]:
                        keywords.append(self._safe_str(kw))
                
                eloc_ids = self._safe_get(article, "ELocationID", default=[])
                doi = ""
                for idt in eloc_ids:
                    if isinstance(idt, dict):
                        if self._safe_get(idt, "EIdType", default="") == "doi":
                            doi = self._safe_str(idt.get("text", ""))
                            break
                
                paper = Paper(
                    pmid=pmid,
                    title=title,
                    abstract=abstract_text,
                    authors=authors,
                    journal=journal,
                    year=year,
                    doi=doi,
                    keywords=keywords
                )
                papers.append(paper)
                
            return papers
            
        except Exception as e:
            print(f"⚠️  PubMed search error: {e}")
            return []
    
    def search_semantic_scholar(
        self,
        query: str,
        year_filter: Optional[int] = None,
        max_results: int = 50
    ) -> List[Paper]:
        """Search Semantic Scholar for papers."""
        if not S2_AVAILABLE:
            print("⚠️  requests not available for Semantic Scholar")
            return []
        
        # Rate limiting: 1 request per second
        if hasattr(self, '_last_s2_request'):
            elapsed = time.time() - self._last_s2_request
            if elapsed < 1.1:  # 1.1 seconds to be safe
                time.sleep(1.1 - elapsed)
        self._last_s2_request = time.time()
            
        headers = {"x-api-key": self.s2_api_key} if self.s2_api_key else {}
        
        try:
            url = "https://api.semanticscholar.org/graph/v1/paper/search"
            
            params = {
                "query": query,
                "limit": max_results,
                "fields": "paperId,title,abstract,authors,year,journal,externalIds,citations,openAccessPdf"
            }
            
            if year_filter:
                params["year"] = f"{year_filter}-{datetime.now().year}"
                
            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=30
            )
            
            if response.status_code != 200:
                print(f"⚠️  S2 API error: {response.status_code}")
                return []
                
            data = response.json()
            
            papers = []
            for item in data.get("data", []):
                external = item.get("externalIds", {})
                
                pmid = external.get("PubMed", "") or item.get("paperId", "")
                
                authors = [a.get("name", "") for a in item.get("authors", [])]
                
                # Handle citations (can be list or int)
                citations_data = item.get("citations", 0)
                if isinstance(citations_data, list):
                    citations_count = len(citations_data) if citations_data else 0
                elif isinstance(citations_data, int):
                    citations_count = citations_data
                else:
                    citations_count = 0
                
                paper = Paper(
                    pmid=pmid,
                    title=item.get("title", "") or "",
                    abstract=item.get("abstract", "") or "",
                    authors=authors,
                    journal=item.get("journal", "") or "",
                    year=item.get("year", 2024),
                    doi=external.get("DOI", "") or "",
                    keywords=[],
                    citations=citations_count
                )
                papers.append(paper)
                
            return papers
            
        except Exception as e:
            print(f"⚠️  Semantic Scholar search error: {e}")
            return []
    
    def search_and_integrate(
        self,
        query: str,
        days_back: int = 180,
        max_results: int = 30
    ) -> List[Paper]:
        """
        Search multiple sources and integrate into knowledge graph.
        """
        print(f"\n🔍 Searching literature for: '{query}'")
        
        # Check cache
        query_hash = f"{query}_{days_back}_{max_results}"
        cached = self._load_cache(query_hash)
        if cached:
            print(f"  📦 Using cached results ({len(cached)} papers)")
            for paper in cached:
                self.kg.add_paper(paper)
            return cached
        
        all_papers = []
        
        # Search Semantic Scholar (primary)
        print("  🌐 Searching Semantic Scholar...")
        s2_results = self.search_semantic_scholar(query, max_results=max_results)
        if s2_results:
            print(f"     Found {len(s2_results)} papers")
            all_papers.extend(s2_results)
        
        # Search PubMed (secondary)
        print("  🌐 Searching PubMed...")
        pubmed_results = self.search_pubmed(query, days_back=days_back, max_results=max_results)
        if pubmed_results:
            print(f"     Found {len(pubmed_results)} papers")
            all_papers.extend(pubmed_results)
        
        # Deduplicate by PMID
        seen = set()
        unique_papers = []
        for paper in all_papers:
            if paper.pmid and paper.pmid not in seen:
                seen.add(paper.pmid)
                unique_papers.append(paper)
        
        # Score by relevance
        for paper in unique_papers:
            paper.relevance_score = self._calculate_relevance(query, paper)
        
        # Sort by relevance
        unique_papers.sort(key=lambda p: p.relevance_score, reverse=True)
        
        # Add to KG
        for paper in unique_papers:
            self.kg.add_paper(paper)
            self._extract_entities(paper)
        
        # Cache results
        self._save_cache(query_hash, unique_papers)
        
        # Log search
        self.search_history.append({
            "query": query,
            "days_back": days_back,
            "results_count": len(unique_papers),
            "timestamp": datetime.now().isoformat()
        })
        
        print(f"  ✅ Total unique papers: {len(unique_papers)}")
        
        return unique_papers[:max_results]
    
    def _calculate_relevance(self, query: str, paper: Paper) -> float:
        """Calculate relevance score for paper."""
        query_lower = query.lower()
        score = 0.0
        
        # Title match
        title_words = paper.title.lower().split()
        query_words = query_lower.split()
        for qw in query_words:
            if qw in title_words:
                score += 2.0
            for tw in title_words:
                if qw in tw or tw in qw:
                    score += 0.5
                    
        # Abstract match
        abstract_lower = paper.abstract.lower()
        for qw in query_words:
            if qw in abstract_lower:
                score += 1.0
                
        # Keyword match
        for kw in paper.keywords:
            kw_lower = kw.lower()
            for qw in query_words:
                if qw in kw_lower:
                    score += 1.5
                    
        # Citation bonus
        if paper.citations > 100:
            score += 1.0
        elif paper.citations > 50:
            score += 0.5
            
        return score
    
    def _extract_entities(self, paper: Paper):
        """Extract entities (genes, diseases, drugs) from paper."""
        text = f"{paper.title} {paper.abstract}"
        
        # Simple gene extraction (HGNC symbols - 2-4 uppercase letters)
        gene_pattern = r'\b[A-Z]{2,4}[0-9]{0,2}\b'
        potential_genes = re.findall(gene_pattern, text)
        
        known_genes = {"SIRT3", "TP53", "EGFR", "BRCA1", "BRCA2", "AKT", "MTOR", 
                      "VEGF", "IL6", "TNF", "IFNG", "HDAC", "PPARG", "GLP1", "SGLT2"}
        
        for gene in potential_genes:
            if gene in known_genes or len(gene) <= 5:
                self.kg.add_entity("gene", gene, paper.pmid)
        
        # Simple disease extraction
        disease_keywords = ["cancer", "diabetes", "alzheimer", "parkinson", "obesity",
                          "fibrosis", "inflammation", "neurodegeneration", "carcinoma"]
        for dk in disease_keywords:
            if dk in text.lower():
                self.kg.add_entity("disease", dk, paper.pmid)
    
    def get_context(
        self,
        query: str,
        days_back: int = 180,
        max_papers: int = 5
    ) -> str:
        """
        Get knowledge graph context for a query.
        
        Returns formatted context string for LLM consumption.
        """
        if not query or not isinstance(query, str):
            query = "test"
        
        papers = self.search_and_integrate(query, days_back=days_back, max_results=max_papers)
        
        if not papers:
            return f"No recent literature found for: {query}"
        
        context_parts = [f"## Recent Literature on '{query}' (last {days_back} days)\n"]
        
        for i, paper in enumerate(papers[:max_papers], 1):
            title = paper.title or "Untitled"
            authors = paper.authors or []
            journal = paper.journal or "Unknown"
            year = paper.year or 2024
            pmid = paper.pmid or "N/A"
            abstract = paper.abstract or "No abstract available"
            
            context_parts.append(f"""
### {i}. {title}
- **Authors:** {', '.join(authors[:3])}{' et al.' if len(authors) > 3 else ''}
- **Journal:** {journal} ({year})
- **PMID:** {pmid}
- **Relevance:** {paper.relevance_score:.2f}
- **Abstract:** {abstract[:500]}{'...' if len(abstract) > 500 else ''}
""")
        
        # Add entity context
        entities = self.kg.entities
        if entities:
            context_parts.append("\n### Key Entities Found:")
            for entity_type, entity_list in entities.items():
                entity_list = list(entity_list)[:10]
                context_parts.append(f"- **{entity_type.title()}:** {', '.join(entity_list)}")
        
        return "\n".join(context_parts)
    
    def get_papers_for_hypothesis(
        self,
        hypothesis: str,
        key_entities: List[str],
        max_papers: int = 10
    ) -> str:
        """
        Get papers specifically relevant to a hypothesis.
        """
        # Search for each key entity
        all_papers = []
        for entity in key_entities:
            papers = self.search_and_integrate(
                entity,
                days_back=730,  # 2 years for hypothesis
                max_results=max_papers // len(key_entities) + 1
            )
            all_papers.extend(papers)
        
        # Deduplicate
        seen = set()
        unique = []
        for p in all_papers:
            if p.pmid not in seen:
                seen.add(p.pmid)
                unique.append(p)
        
        # Sort by relevance to hypothesis
        for p in unique:
            p.relevance_score = self._calculate_relevance(hypothesis, p)
        
        unique.sort(key=lambda x: x.relevance_score, reverse=True)
        
        # Format
        context = f"## Literature Context for Hypothesis\n\n**Hypothesis:** {hypothesis}\n\n"
        context += f"**Relevant Papers:** {len(unique)}\n\n"
        
        for i, paper in enumerate(unique[:max_papers], 1):
            context += f"**{i}. {paper.title}** ({paper.year})\n"
            context += f"   - {paper.abstract[:300]}...\n\n"
        
        return context


# ─── CLI Demo ────────────────────────────────────────────────────────────────

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="ARP v5 - Dynamic Literature KG")
    parser.add_argument("query", help="Search query (gene, disease, drug)")
    parser.add_argument("--days", type=int, default=180, help="Days back to search")
    parser.add_argument("--max", type=int, default=10, help="Max papers")
    parser.add_argument("--s2-key", help="Semantic Scholar API key")
    
    args = parser.parse_args()
    
    kg = DynamicLiteratureKG(s2_api_key=args.s2_key or "")
    
    print(f"Searching for: {args.query}")
    context = kg.get_context(args.query, days_back=args.days, max_papers=args.max)
    
    print("\n" + "="*60)
    print(context)
    print("="*60)


if __name__ == "__main__":
    main()
