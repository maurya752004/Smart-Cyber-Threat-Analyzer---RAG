"""
Threat Search & Retrieval Module
Provides semantic search interface for threat intelligence retrieval
Used in RAG (Retrieval-Augmented Generation) pipeline for Day 4
"""

import json
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
import faiss


class ThreatSearchEngine:
    """High-level interface for semantic threat search and retrieval"""
    
    def __init__(
        self,
        index_path: str = 'threat_index.faiss',
        metadata_path: str = 'threat_metadata.pkl',
        threats_path: str = 'processed_threats.json',
        model_name: str = 'all-MiniLM-L6-v2'
    ):
        """Initialize threat search engine"""
        self.index_path = Path(index_path)
        self.metadata_path = Path(metadata_path)
        self.threats_path = Path(threats_path)
        
        # Load model
        self.model = SentenceTransformer(model_name)
        
        # Load FAISS index and metadata
        self.index = faiss.read_index(str(self.index_path))
        
        with open(self.metadata_path, 'rb') as f:
            self.metadata = pickle.load(f)
        
        self.threat_ids = self.metadata['threat_ids']
        self.threat_metadata = self.metadata['threat_metadata']
        self.embedding_dim = self.metadata['embedding_dim']
        
        # Load full threat data
        with open(self.threats_path, 'r') as f:
            data = json.load(f)
        
        self.threats_by_id = {t['id']: t for t in data.get('threats', [])}
        self.threat_descriptions = data.get('threat_descriptions', {})
        
        print(f"✅ Threat Search Engine Initialized")
        print(f"   - Threats loaded: {len(self.threat_ids)}")
        print(f"   - Embedding dimension: {self.embedding_dim}")
        print(f"   - Model: {self.metadata.get('model_name', 'unknown')}")
    
    def search(
        self,
        query: str,
        top_k: int = 10,
        return_full_threats: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic search on threat database
        
        Args:
            query: Search query string
            top_k: Number of results to return
            return_full_threats: Include full threat details in results
            
        Returns:
            List of matching threats with similarity scores
        """
        # Embed query
        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True
        ).astype('float32')
        
        # Search FAISS index
        distances, indices = self.index.search(
            query_embedding,
            min(top_k, self.index.ntotal)
        )
        
        results = []
        for rank, (distance, idx) in enumerate(zip(distances[0], indices[0]), 1):
            if idx == -1:  # Invalid result
                continue
            
            threat_id = self.threat_ids[idx]
            meta = self.threat_metadata[idx]
            
            result = {
                'rank': rank,
                'distance': float(distance),
                'similarity': float(1 / (1 + distance)),
                'threat_id': threat_id,
                'threat_type': meta['threat_type'],
                'threat_name': meta['name'],
                'risk_level': meta['risk_level'],
                'category': meta['category'],
            }
            
            # Include full threat details if requested
            if return_full_threats:
                threat = self.threats_by_id.get(threat_id, {})
                result['threat_metadata'] = threat.get('threat_metadata', {})
                result['network_flow'] = threat.get('network_flow', {})
                result['features'] = threat.get('features', {})
            
            results.append(result)
        
        return results
    
    def search_by_threat_type(
        self,
        threat_type: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Retrieve threats of a specific type
        
        Args:
            threat_type: Type of threat to search for
            limit: Maximum number of results
            
        Returns:
            List of threats matching the type
        """
        matching_threats = []
        
        for threat_id, meta in zip(self.threat_ids, self.threat_metadata):
            if meta['threat_type'] == threat_type:
                threat = self.threats_by_id.get(threat_id, {})
                matching_threats.append({
                    'threat_id': threat_id,
                    'threat_type': meta['threat_type'],
                    'threat_name': meta['name'],
                    'risk_level': meta['risk_level'],
                    'threat_metadata': threat.get('threat_metadata', {}),
                    'features': threat.get('features', {}),
                })
                
                if len(matching_threats) >= limit:
                    break
        
        return matching_threats
    
    def get_threat_description(self, threat_type: str) -> Optional[Dict[str, Any]]:
        """
        Get threat metadata and description
        
        Args:
            threat_type: Type of threat
            
        Returns:
            Threat description metadata
        """
        return self.threat_descriptions.get(threat_type)
    
    def get_high_risk_threats(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get highest risk threats from database
        
        Args:
            limit: Maximum number of threats
            
        Returns:
            List of high-risk threats
        """
        risk_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
        
        high_risk = []
        for threat_id, meta in zip(self.threat_ids, self.threat_metadata):
            risk_level = meta.get('risk_level', 'Unknown')
            risk_score = risk_order.get(risk_level, 999)
            
            if risk_score <= 1:  # Critical or High
                threat = self.threats_by_id.get(threat_id, {})
                high_risk.append({
                    'threat_id': threat_id,
                    'threat_type': meta['threat_type'],
                    'threat_name': meta['name'],
                    'risk_level': risk_level,
                    'category': meta['category'],
                    'threat_metadata': threat.get('threat_metadata', {}),
                })
                
                if len(high_risk) >= limit:
                    break
        
        return sorted(
            high_risk,
            key=lambda x: (risk_order.get(x['risk_level'], 999), x['threat_name'])
        )
    
    def search_by_category(
        self,
        category: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search threats by attack category
        
        Args:
            category: Threat category (e.g., 'Volumetric Attack', 'Malware')
            limit: Maximum number of results
            
        Returns:
            List of threats in category
        """
        matching = []
        
        for threat_id, meta in zip(self.threat_ids, self.threat_metadata):
            if meta['category'] == category:
                threat = self.threats_by_id.get(threat_id, {})
                matching.append({
                    'threat_id': threat_id,
                    'threat_type': meta['threat_type'],
                    'threat_name': meta['name'],
                    'risk_level': meta['risk_level'],
                    'threat_metadata': threat.get('threat_metadata', {}),
                })
                
                if len(matching) >= limit:
                    break
        
        return matching
    
    def get_context_for_rag(
        self,
        query: str,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Get context data for RAG generation
        Retrieves threats and creates context for language model response generation
        
        Args:
            query: User query
            top_k: Number of context threats to retrieve
            
        Returns:
            Context dict ready for RAG prompt injection
        """
        search_results = self.search(query, top_k=top_k, return_full_threats=True)
        
        context = {
            'query': query,
            'search_results': search_results,
            'threat_context': []
        }
        
        # Build rich context for each result
        for result in search_results:
            threat_type = result['threat_type']
            description = self.get_threat_description(threat_type) or {}
            
            ctx = {
                'threat_name': result['threat_name'],
                'threat_type': threat_type,
                'similarity': result['similarity'],
                'risk_level': result['risk_level'],
                'category': result['category'],
                'full_description': description.get('description', ''),
                'indicators': description.get('indicators', []),
                'mitigation': description.get('mitigation', ''),
                'network_flow': result.get('network_flow', {}),
                'features': result.get('features', {}),
            }
            
            context['threat_context'].append(ctx)
        
        return context


# Example usage
if __name__ == '__main__':
    # Initialize search engine
    engine = ThreatSearchEngine()
    
    # Example 1: Semantic search
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Semantic Search")
    print("=" * 80)
    
    query = "High volume attack overwhelming servers"
    results = engine.search(query, top_k=5)
    
    print(f"\nQuery: '{query}'")
    print(f"Found {len(results)} relevant threats:\n")
    
    for r in results:
        print(f"[{r['rank']}] {r['threat_name']} (Similarity: {r['similarity']:.3f})")
        print(f"    Type: {r['threat_type']} | Risk: {r['risk_level']}")
        if r['threat_metadata']:
            print(f"    Description: {r['threat_metadata'].get('description', '')[:100]}...")
        print()
    
    # Example 2: Get context for RAG
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Get Context for RAG")
    print("=" * 80)
    
    rag_context = engine.get_context_for_rag(query, top_k=3)
    
    print(f"\nRAG Context Ready:")
    print(f"  - Query: {rag_context['query']}")
    print(f"  - Retrieved threats: {len(rag_context['threat_context'])}")
    print(f"  - Context sources: {[t['threat_name'] for t in rag_context['threat_context']]}")
    
    # Example 3: High risk threats
    print("\n" + "=" * 80)
    print("EXAMPLE 3: High-Risk Threats")
    print("=" * 80)
    
    high_risk = engine.get_high_risk_threats(limit=5)
    print(f"\nHigh-Risk Threats:")
    
    for threat in high_risk:
        print(f"  - {threat['threat_name']} ({threat['threat_type']})")
        print(f"    Risk: {threat['risk_level']} | Category: {threat['category']}")
    
    print("\n" + "=" * 80)
