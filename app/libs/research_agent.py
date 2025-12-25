"""
Research Agent Module

Autonomous research agent for CTF challenges.
Searches CTFtime, HackTricks, GitHub, and other resources.

Features:
- Search CTFtime writeups
- Query HackTricks for techniques
- Find similar challenges
- Suggest tools based on challenge type
- Extract and summarize information

Usage:
    agent = ResearchAgent()
    results = await agent.research("pickle RCE techniques")
    similar = await agent.find_similar_challenges("Antakshari", "graph-theory")
"""

import asyncio
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime

try:
    import aiohttp
    from bs4 import BeautifulSoup
except ImportError:
    aiohttp = None
    BeautifulSoup = None

logger = logging.getLogger(__name__)


@dataclass
class ResearchResult:
    """A single research result"""
    title: str
    url: str
    source: str
    snippet: str
    relevance_score: float = 0.0
    timestamp: Optional[datetime] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class ToolSuggestion:
    """Tool suggestion for a challenge"""
    name: str
    description: str
    category: str
    install_command: Optional[str] = None
    usage_example: Optional[str] = None
    relevance_score: float = 0.0


class ResearchAgent:
    """Autonomous research agent for CTF challenges"""
    
    # Known CTF resource URLs
    CTFTIME_API = "https://ctftime.org/api/v1"
    HACKTRICKS_BASE = "https://book.hacktricks.xyz"
    GITHUB_SEARCH = "https://api.github.com/search"
    
    # Tool database for suggestions
    TOOL_DATABASE = {
        'web': [
            {
                'name': 'Burp Suite',
                'description': 'Web vulnerability scanner and proxy',
                'category': 'web',
                'usage_example': 'Intercept and modify HTTP requests'
            },
            {
                'name': 'sqlmap',
                'description': 'Automated SQL injection tool',
                'category': 'web',
                'install_command': 'pip install sqlmap',
                'usage_example': 'sqlmap -u "http://target.com?id=1"'
            },
            {
                'name': 'dirb',
                'description': 'Web content scanner',
                'category': 'web',
                'install_command': 'apt install dirb',
                'usage_example': 'dirb http://target.com'
            }
        ],
        'crypto': [
            {
                'name': 'RsaCtfTool',
                'description': 'RSA attack tool',
                'category': 'crypto',
                'install_command': 'git clone https://github.com/RsaCtfTool/RsaCtfTool',
                'usage_example': 'python RsaCtfTool.py --publickey pubkey.pem --uncipherfile cipher.txt'
            },
            {
                'name': 'hashcat',
                'description': 'Advanced password cracking',
                'category': 'crypto',
                'install_command': 'apt install hashcat',
                'usage_example': 'hashcat -m 0 -a 0 hash.txt wordlist.txt'
            }
        ],
        'pickle': [
            {
                'name': 'fickling',
                'description': 'Pickle security scanner',
                'category': 'pickle',
                'install_command': 'pip install fickling',
                'usage_example': 'fickling suspicious.pkl'
            },
            {
                'name': 'pickletools',
                'description': 'Pickle disassembler (built-in)',
                'category': 'pickle',
                'usage_example': 'python -m pickletools file.pkl'
            }
        ],
        'graph': [
            {
                'name': 'networkx',
                'description': 'Graph theory library',
                'category': 'graph',
                'install_command': 'pip install networkx',
                'usage_example': 'import networkx as nx; G = nx.Graph()'
            },
            {
                'name': 'graph-tool',
                'description': 'Efficient graph analysis',
                'category': 'graph',
                'install_command': 'apt install python3-graph-tool',
                'usage_example': 'from graph_tool.all import *'
            }
        ],
        'binary': [
            {
                'name': 'gdb',
                'description': 'GNU debugger',
                'category': 'binary',
                'install_command': 'apt install gdb',
                'usage_example': 'gdb ./binary'
            },
            {
                'name': 'pwntools',
                'description': 'CTF framework and exploit development',
                'category': 'binary',
                'install_command': 'pip install pwntools',
                'usage_example': 'from pwn import *'
            }
        ],
        'forensics': [
            {
                'name': 'binwalk',
                'description': 'Firmware analysis tool',
                'category': 'forensics',
                'install_command': 'apt install binwalk',
                'usage_example': 'binwalk -e firmware.bin'
            },
            {
                'name': 'exiftool',
                'description': 'Read/write metadata',
                'category': 'forensics',
                'install_command': 'apt install exiftool',
                'usage_example': 'exiftool image.jpg'
            }
        ]
    }
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        if aiohttp:
            self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def research(self, query: str, max_results: int = 10) -> List[ResearchResult]:
        """
        Perform comprehensive research on a topic
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
        
        Returns:
            List of research results
        """
        results = []
        
        # Search multiple sources in parallel
        tasks = [
            self._search_ctftime(query),
            self._search_github(query),
            self._search_hacktricks(query),
        ]
        
        search_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Combine and rank results
        for source_results in search_results:
            if isinstance(source_results, Exception):
                logger.error(f"Search error: {source_results}")
                continue
            if source_results:
                results.extend(source_results)
        
        # Sort by relevance
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return results[:max_results]
    
    async def _search_ctftime(self, query: str) -> List[ResearchResult]:
        """Search CTFtime for writeups"""
        results = []
        
        if not self.session:
            return results
        
        try:
            # Search CTFtime events
            url = f"{self.CTFTIME_API}/events/"
            params = {'limit': 20}
            
            async with self.session.get(url, params=params, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    for event in data:
                        # Simple relevance check
                        title = event.get('title', '')
                        description = event.get('description', '')
                        
                        if self._matches_query(query, title + ' ' + description):
                            results.append(ResearchResult(
                                title=title,
                                url=event.get('url', event.get('ctftime_url', '')),
                                source='CTFtime',
                                snippet=description[:200],
                                relevance_score=self._calculate_relevance(query, title + ' ' + description),
                                metadata={'event_id': event.get('id')}
                            ))
        
        except Exception as e:
            logger.error(f"CTFtime search error: {e}")
        
        return results
    
    async def _search_github(self, query: str) -> List[ResearchResult]:
        """Search GitHub for CTF writeups and tools"""
        results = []
        
        if not self.session:
            return results
        
        try:
            # Search GitHub repositories
            url = f"{self.GITHUB_SEARCH}/repositories"
            params = {
                'q': f"{query} ctf writeup",
                'sort': 'stars',
                'order': 'desc',
                'per_page': 10
            }
            
            async with self.session.get(url, params=params, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    for repo in data.get('items', []):
                        results.append(ResearchResult(
                            title=repo.get('full_name', ''),
                            url=repo.get('html_url', ''),
                            source='GitHub',
                            snippet=repo.get('description', '')[:200],
                            relevance_score=self._calculate_relevance(
                                query,
                                repo.get('name', '') + ' ' + repo.get('description', '')
                            ),
                            metadata={
                                'stars': repo.get('stargazers_count', 0),
                                'language': repo.get('language', '')
                            }
                        ))
        
        except Exception as e:
            logger.error(f"GitHub search error: {e}")
        
        return results
    
    async def _search_hacktricks(self, query: str) -> List[ResearchResult]:
        """Search HackTricks for techniques"""
        results = []
        
        # HackTricks doesn't have a public API, so we'll return known resources
        # based on keywords in the query
        
        hacktricks_topics = {
            'pickle': 'pentesting-web/deserialization/python-yaml-deserialization',
            'deserialization': 'pentesting-web/deserialization',
            'sql injection': 'pentesting-web/sql-injection',
            'xss': 'pentesting-web/xss-cross-site-scripting',
            'ssrf': 'pentesting-web/ssrf-server-side-request-forgery',
            'rce': 'pentesting-web/command-injection',
            'jwt': 'pentesting-web/hacking-jwt-json-web-tokens',
        }
        
        query_lower = query.lower()
        for keyword, path in hacktricks_topics.items():
            if keyword in query_lower:
                url = f"{self.HACKTRICKS_BASE}/{path}"
                results.append(ResearchResult(
                    title=f"HackTricks: {keyword.title()}",
                    url=url,
                    source='HackTricks',
                    snippet=f"Comprehensive guide on {keyword}",
                    relevance_score=0.9,
                    metadata={'topic': keyword}
                ))
        
        return results
    
    def _matches_query(self, query: str, text: str) -> bool:
        """Check if text matches query"""
        query_terms = query.lower().split()
        text_lower = text.lower()
        
        # Match if any query term is in text
        return any(term in text_lower for term in query_terms)
    
    def _calculate_relevance(self, query: str, text: str) -> float:
        """Calculate relevance score (0-1)"""
        query_terms = set(query.lower().split())
        text_terms = set(text.lower().split())
        
        if not query_terms:
            return 0.0
        
        # Jaccard similarity
        intersection = query_terms & text_terms
        union = query_terms | text_terms
        
        return len(intersection) / len(union) if union else 0.0
    
    async def find_similar_challenges(
        self,
        challenge_name: str,
        category: Optional[str] = None
    ) -> List[ResearchResult]:
        """Find similar CTF challenges"""
        query = challenge_name
        if category:
            query += f" {category}"
        
        query += " CTF challenge"
        
        return await self.research(query, max_results=5)
    
    def suggest_tools(self, category: str, keywords: Optional[List[str]] = None) -> List[ToolSuggestion]:
        """
        Suggest tools for a challenge category
        
        Args:
            category: Challenge category (web, crypto, binary, etc.)
            keywords: Additional keywords to refine suggestions
        
        Returns:
            List of tool suggestions
        """
        category_lower = category.lower()
        
        # Get tools for category
        tools = []
        for cat, tool_list in self.TOOL_DATABASE.items():
            if cat in category_lower or category_lower in cat:
                for tool in tool_list:
                    suggestion = ToolSuggestion(**tool)
                    
                    # Calculate relevance based on keywords
                    if keywords:
                        tool_text = f"{tool['name']} {tool['description']}".lower()
                        matches = sum(1 for kw in keywords if kw.lower() in tool_text)
                        suggestion.relevance_score = matches / len(keywords)
                    else:
                        suggestion.relevance_score = 1.0
                    
                    tools.append(suggestion)
        
        # Sort by relevance
        tools.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return tools
    
    def analyze_challenge_type(self, description: str) -> Dict[str, Any]:
        """
        Analyze challenge description to determine type and suggest approach
        
        Args:
            description: Challenge description text
        
        Returns:
            Analysis with category, keywords, and suggestions
        """
        desc_lower = description.lower()
        
        # Pattern matching for categories
        patterns = {
            'web': ['web', 'http', 'server', 'api', 'website', 'cookie', 'session'],
            'crypto': ['cipher', 'encrypt', 'decrypt', 'rsa', 'hash', 'key'],
            'binary': ['binary', 'executable', 'reverse', 'pwn', 'buffer overflow'],
            'forensics': ['forensics', 'image', 'pcap', 'memory', 'disk'],
            'misc': ['misc', 'miscellaneous'],
            'pickle': ['pickle', 'serialization', 'deserialization'],
            'graph': ['graph', 'network', 'nodes', 'edges', 'actor']
        }
        
        # Score each category
        scores = {}
        matched_keywords = []
        
        for category, keywords in patterns.items():
            score = sum(1 for kw in keywords if kw in desc_lower)
            if score > 0:
                scores[category] = score
                matched_keywords.extend([kw for kw in keywords if kw in desc_lower])
        
        # Determine primary category
        primary_category = max(scores, key=scores.get) if scores else 'unknown'
        
        return {
            'category': primary_category,
            'confidence': scores.get(primary_category, 0) / 10.0,
            'keywords': list(set(matched_keywords)),
            'all_scores': scores,
            'suggested_tools': [t.name for t in self.suggest_tools(primary_category)[:3]]
        }
    
    def format_results(self, results: List[ResearchResult]) -> str:
        """Format research results as readable text"""
        if not results:
            return "No results found."
        
        lines = ["🔍 **Research Results**\n"]
        
        for i, result in enumerate(results, 1):
            lines.append(f"**{i}. {result.title}**")
            lines.append(f"   📌 Source: {result.source}")
            lines.append(f"   🔗 {result.url}")
            if result.snippet:
                lines.append(f"   📝 {result.snippet[:150]}...")
            lines.append("")
        
        return '\n'.join(lines)
    
    def format_tool_suggestions(self, tools: List[ToolSuggestion]) -> str:
        """Format tool suggestions as readable text"""
        if not tools:
            return "No tool suggestions available."
        
        lines = ["🛠️ **Suggested Tools**\n"]
        
        for tool in tools:
            lines.append(f"**{tool.name}** - {tool.description}")
            if tool.install_command:
                lines.append(f"   📦 Install: `{tool.install_command}`")
            if tool.usage_example:
                lines.append(f"   💡 Usage: `{tool.usage_example}`")
            lines.append("")
        
        return '\n'.join(lines)
