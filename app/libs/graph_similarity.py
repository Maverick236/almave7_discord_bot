"""
Graph-Based Challenge Similarity (ICML-Inspired)
Uses graph neural network concepts for better CTF challenge similarity matching.
Analyzes relationships between challenges, techniques, and solutions.
"""

import json
import logging
from typing import List, Dict, Set, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path
from collections import defaultdict
import re

logger = logging.getLogger(__name__)


@dataclass
class ChallengeNode:
    """Represents a CTF challenge as a node in the knowledge graph."""
    id: str
    name: str
    category: str
    tags: Set[str]
    techniques: Set[str]
    difficulty: str
    solved: bool = False
    writeup_url: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'tags': list(self.tags),
            'techniques': list(self.techniques),
            'difficulty': self.difficulty,
            'solved': self.solved,
            'writeup_url': self.writeup_url
        }


@dataclass
class Edge:
    """Represents relationship between two challenges."""
    source: str
    target: str
    relationship: str  # 'similar_technique', 'same_category', 'solved_together', etc.
    weight: float


class ChallengeKnowledgeGraph:
    """
    Knowledge graph for CTF challenges.
    Uses graph-based similarity for better recommendations.
    """
    
    def __init__(self, storage_path: str = "bot_memory"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        self.graph_file = self.storage_path / "challenge_graph.json"
        
        # Graph structure
        self.nodes: Dict[str, ChallengeNode] = {}
        self.edges: List[Edge] = []
        self.adjacency: Dict[str, Set[str]] = defaultdict(set)
        
        # Technique embeddings (simplified)
        self.technique_clusters = self._build_technique_clusters()
        
        self.load_graph()
    
    def _build_technique_clusters(self) -> Dict[str, Set[str]]:
        """Build clusters of related techniques."""
        return {
            'web_exploitation': {
                'sql_injection', 'xss', 'csrf', 'ssrf', 'lfi', 'rfi', 
                'command_injection', 'xxe', 'deserialization'
            },
            'binary_exploitation': {
                'buffer_overflow', 'rop', 'format_string', 'heap_exploitation',
                'use_after_free', 'integer_overflow', 'shellcode'
            },
            'cryptography': {
                'rsa', 'aes', 'hash_collision', 'padding_oracle', 'ecb',
                'side_channel', 'weak_keys', 'known_plaintext'
            },
            'reverse_engineering': {
                'decompilation', 'dynamic_analysis', 'anti_debug', 'obfuscation',
                'vm_reversing', 'malware_analysis', 'protocol_analysis'
            },
            'forensics': {
                'steganography', 'memory_forensics', 'network_forensics',
                'file_carving', 'timeline_analysis', 'artifact_analysis'
            },
            'pwn': {
                'ret2libc', 'rop_chain', 'shellcode_injection', 'aslr_bypass',
                'stack_pivot', 'heap_feng_shui', 'tcache_attack'
            },
            'misc': {
                'osint', 'programming', 'math', 'logic_puzzle', 'game_hacking'
            }
        }
    
    def load_graph(self):
        """Load graph from disk."""
        if self.graph_file.exists():
            try:
                with open(self.graph_file, 'r') as f:
                    data = json.load(f)
                
                # Load nodes
                for node_id, node_data in data.get('nodes', {}).items():
                    self.nodes[node_id] = ChallengeNode(
                        id=node_id,
                        name=node_data['name'],
                        category=node_data['category'],
                        tags=set(node_data['tags']),
                        techniques=set(node_data['techniques']),
                        difficulty=node_data['difficulty'],
                        solved=node_data.get('solved', False),
                        writeup_url=node_data.get('writeup_url')
                    )
                
                # Load edges
                for edge_data in data.get('edges', []):
                    edge = Edge(
                        source=edge_data['source'],
                        target=edge_data['target'],
                        relationship=edge_data['relationship'],
                        weight=edge_data['weight']
                    )
                    self.edges.append(edge)
                    self.adjacency[edge.source].add(edge.target)
                    self.adjacency[edge.target].add(edge.source)
                
                logger.info("challenge_graph_loaded", extra={
                    'nodes': len(self.nodes),
                    'edges': len(self.edges)
                })
            except Exception as e:
                logger.error("graph_load_error", extra={"error": str(e)})
    
    def save_graph(self):
        """Save graph to disk."""
        try:
            data = {
                'nodes': {
                    node_id: node.to_dict() 
                    for node_id, node in self.nodes.items()
                },
                'edges': [
                    {
                        'source': edge.source,
                        'target': edge.target,
                        'relationship': edge.relationship,
                        'weight': edge.weight
                    }
                    for edge in self.edges
                ]
            }
            
            with open(self.graph_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info("challenge_graph_saved")
        except Exception as e:
            logger.error("graph_save_error", extra={"error": str(e)})
    
    def add_challenge(
        self,
        name: str,
        category: str,
        tags: List[str],
        techniques: List[str],
        difficulty: str,
        writeup_url: Optional[str] = None
    ) -> str:
        """Add a challenge to the graph."""
        challenge_id = self._generate_id(name)
        
        node = ChallengeNode(
            id=challenge_id,
            name=name,
            category=category.lower(),
            tags=set(t.lower() for t in tags),
            techniques=set(t.lower() for t in techniques),
            difficulty=difficulty.lower(),
            writeup_url=writeup_url
        )
        
        self.nodes[challenge_id] = node
        
        # Create edges to similar challenges
        self._create_edges_for_node(challenge_id)
        
        self.save_graph()
        return challenge_id
    
    def _generate_id(self, name: str) -> str:
        """Generate unique ID for challenge."""
        base_id = re.sub(r'[^a-z0-9]+', '_', name.lower())
        
        # Handle duplicates
        if base_id not in self.nodes:
            return base_id
        
        counter = 1
        while f"{base_id}_{counter}" in self.nodes:
            counter += 1
        return f"{base_id}_{counter}"
    
    def _create_edges_for_node(self, node_id: str):
        """Create edges connecting new node to similar challenges."""
        node = self.nodes[node_id]
        
        for other_id, other_node in self.nodes.items():
            if other_id == node_id:
                continue
            
            # Calculate similarity and create edge if significant
            similarity = self._calculate_node_similarity(node, other_node)
            
            if similarity > 0.3:  # Threshold for connection
                relationship = self._determine_relationship(node, other_node)
                edge = Edge(
                    source=node_id,
                    target=other_id,
                    relationship=relationship,
                    weight=similarity
                )
                self.edges.append(edge)
                self.adjacency[node_id].add(other_id)
                self.adjacency[other_id].add(node_id)
    
    def _calculate_node_similarity(
        self,
        node1: ChallengeNode,
        node2: ChallengeNode
    ) -> float:
        """
        Calculate similarity between two challenges.
        Uses multiple features like GNN message passing.
        """
        similarity = 0.0
        
        # Category match (strong signal)
        if node1.category == node2.category:
            similarity += 0.4
        
        # Technique overlap (strongest signal)
        if node1.techniques and node2.techniques:
            technique_overlap = len(node1.techniques & node2.techniques)
            technique_union = len(node1.techniques | node2.techniques)
            jaccard_techniques = technique_overlap / technique_union if technique_union > 0 else 0
            similarity += 0.5 * jaccard_techniques
        
        # Tag overlap
        if node1.tags and node2.tags:
            tag_overlap = len(node1.tags & node2.tags)
            tag_union = len(node1.tags | node2.tags)
            jaccard_tags = tag_overlap / tag_union if tag_union > 0 else 0
            similarity += 0.3 * jaccard_tags
        
        # Technique cluster similarity (semantic understanding)
        cluster_sim = self._cluster_similarity(node1.techniques, node2.techniques)
        similarity += 0.2 * cluster_sim
        
        return min(1.0, similarity)
    
    def _cluster_similarity(self, techniques1: Set[str], techniques2: Set[str]) -> float:
        """Calculate similarity based on technique clusters."""
        if not techniques1 or not techniques2:
            return 0.0
        
        # Find which clusters each technique belongs to
        clusters1 = set()
        clusters2 = set()
        
        for cluster_name, cluster_techniques in self.technique_clusters.items():
            if techniques1 & cluster_techniques:
                clusters1.add(cluster_name)
            if techniques2 & cluster_techniques:
                clusters2.add(cluster_name)
        
        if not clusters1 or not clusters2:
            return 0.0
        
        # Jaccard similarity of clusters
        overlap = len(clusters1 & clusters2)
        union = len(clusters1 | clusters2)
        
        return overlap / union if union > 0 else 0.0
    
    def _determine_relationship(
        self,
        node1: ChallengeNode,
        node2: ChallengeNode
    ) -> str:
        """Determine type of relationship between nodes."""
        if node1.category == node2.category:
            if node1.techniques & node2.techniques:
                return 'same_technique'
            return 'same_category'
        elif node1.techniques & node2.techniques:
            return 'shared_technique'
        elif node1.tags & node2.tags:
            return 'similar_tags'
        else:
            return 'weak_similarity'
    
    def find_similar_challenges(
        self,
        challenge_name: str,
        top_k: int = 5
    ) -> List[Tuple[ChallengeNode, float]]:
        """
        Find similar challenges using graph-based similarity.
        Like GNN aggregation over neighborhood.
        """
        # Find the challenge node
        challenge_id = None
        for node_id, node in self.nodes.items():
            if node.name.lower() == challenge_name.lower():
                challenge_id = node_id
                break
        
        if not challenge_id:
            # Try partial match
            for node_id, node in self.nodes.items():
                if challenge_name.lower() in node.name.lower():
                    challenge_id = node_id
                    break
        
        if not challenge_id:
            return []
        
        # Get direct neighbors (1-hop)
        direct_neighbors = []
        for edge in self.edges:
            if edge.source == challenge_id:
                neighbor = self.nodes[edge.target]
                direct_neighbors.append((neighbor, edge.weight))
            elif edge.target == challenge_id:
                neighbor = self.nodes[edge.source]
                direct_neighbors.append((neighbor, edge.weight))
        
        # Sort by weight and return top k
        direct_neighbors.sort(key=lambda x: x[1], reverse=True)
        return direct_neighbors[:top_k]
    
    def find_by_technique(self, technique: str, top_k: int = 10) -> List[ChallengeNode]:
        """Find challenges using a specific technique."""
        technique_lower = technique.lower()
        
        matches = []
        for node in self.nodes.values():
            if technique_lower in node.techniques:
                matches.append(node)
        
        return matches[:top_k]
    
    def find_by_category(self, category: str, top_k: int = 10) -> List[ChallengeNode]:
        """Find challenges in a category."""
        category_lower = category.lower()
        
        matches = []
        for node in self.nodes.values():
            if node.category == category_lower:
                matches.append(node)
        
        return matches[:top_k]
    
    def recommend_next_challenges(
        self,
        solved_challenges: List[str],
        difficulty_preference: Optional[str] = None
    ) -> List[Tuple[ChallengeNode, float, str]]:
        """
        Recommend next challenges based on solved history.
        Uses graph structure for recommendations.
        """
        if not solved_challenges:
            return []
        
        # Aggregate features from solved challenges
        solved_nodes = []
        for name in solved_challenges:
            for node_id, node in self.nodes.items():
                if node.name.lower() == name.lower():
                    solved_nodes.append(node)
                    break
        
        if not solved_nodes:
            return []
        
        # Aggregate techniques and tags from solved challenges
        aggregated_techniques = set()
        aggregated_tags = set()
        for node in solved_nodes:
            aggregated_techniques.update(node.techniques)
            aggregated_tags.update(node.tags)
        
        # Score unsolved challenges
        recommendations = []
        for node_id, node in self.nodes.items():
            if node.solved or node.name in solved_challenges:
                continue
            
            # Skip if difficulty preference doesn't match
            if difficulty_preference and node.difficulty != difficulty_preference.lower():
                continue
            
            # Calculate recommendation score
            technique_overlap = len(node.techniques & aggregated_techniques)
            tag_overlap = len(node.tags & aggregated_tags)
            
            score = 0.0
            score += technique_overlap * 0.7  # Techniques weighted more
            score += tag_overlap * 0.3
            
            # Reason for recommendation
            reason = []
            if technique_overlap > 0:
                shared = node.techniques & aggregated_techniques
                reason.append(f"Uses: {', '.join(list(shared)[:2])}")
            if tag_overlap > 0:
                shared_tags = node.tags & aggregated_tags
                reason.append(f"Tags: {', '.join(list(shared_tags)[:2])}")
            
            reason_str = " | ".join(reason) if reason else "Similar style"
            
            if score > 0:
                recommendations.append((node, score, reason_str))
        
        # Sort by score
        recommendations.sort(key=lambda x: x[1], reverse=True)
        
        return recommendations[:10]
    
    def get_stats(self) -> Dict:
        """Get graph statistics."""
        categories = defaultdict(int)
        difficulties = defaultdict(int)
        
        for node in self.nodes.values():
            categories[node.category] += 1
            difficulties[node.difficulty] += 1
        
        return {
            'total_challenges': len(self.nodes),
            'total_edges': len(self.edges),
            'categories': dict(categories),
            'difficulties': dict(difficulties),
            'avg_degree': len(self.edges) * 2 / len(self.nodes) if self.nodes else 0
        }


# Convenience function
def create_challenge_graph(storage_path: str = "bot_memory") -> ChallengeKnowledgeGraph:
    """Create a challenge knowledge graph."""
    return ChallengeKnowledgeGraph(storage_path)
