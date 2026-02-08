"""
Smart Cyber Threat Analyzer - Day 3: Embeddings & FAISS Vector Search
Generates text embeddings for threat records and creates semantic search index
"""

import os
import json
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from tqdm import tqdm
import warnings
import pickle

# Embedding libraries
from sentence_transformers import SentenceTransformer
import faiss

warnings.filterwarnings('ignore')

# ============================================================================
# THREAT DESCRIPTIONS AND METADATA
# ============================================================================

THREAT_DESCRIPTIONS = {
    'BENIGN': {
        'name': 'Benign Traffic',
        'category': 'Normal',
        'risk_level': 'Low',
        'description': 'Normal network traffic with no detected malicious activity. Baseline benign traffic patterns from legitimate user behavior.',
        'indicators': ['Normal packet sizes', 'Regular flow duration', 'Standard port usage', 'Consistent packet rates'],
        'mitigation': 'Monitor for deviations from baseline behavior'
    },
    'DDoS': {
        'name': 'Distributed Denial of Service',
        'category': 'Volumetric Attack',
        'risk_level': 'Critical',
        'description': 'Distributed Denial of Service attack attempting to overwhelm target resources with traffic from multiple sources. Characterized by high packet rates and flow volume.',
        'indicators': ['Extremely high packet rate', 'Large number of flows', 'High bytes/second', 'Low packet size variation', 'Multiple source IPs'],
        'mitigation': 'Deploy DDoS mitigation, rate limiting, and traffic filtering'
    },
    'PortScan': {
        'name': 'Port Scanning',
        'category': 'Reconnaissance',
        'risk_level': 'Medium',
        'description': 'Network reconnaissance activity scanning multiple ports on target systems to identify open services. Used to map network topology and identify vulnerabilities.',
        'indicators': ['Multiple connections to different ports', 'Short flow durations', 'High number of failed connections', 'Sequential port patterns'],
        'mitigation': 'Implement firewall rules, IDS/IPS, limit port exposure'
    },
    'Bot': {
        'name': 'Bot Activity',
        'category': 'Malware',
        'risk_level': 'High',
        'description': 'Network traffic from compromised systems (botnets) communicating with command and control servers. Indicates system compromise and potential data exfiltration.',
        'indicators': ['Unusual outbound connections', 'Beaconing behavior', 'Known botnet signatures', 'Irregular packet patterns'],
        'mitigation': 'System cleanup, network segmentation, block C&C servers'
    },
    'Infiltration': {
        'name': 'Data Infiltration',
        'category': 'Data Exfiltration',
        'risk_level': 'Critical',
        'description': 'Unauthorized data exfiltration from internal systems to external destinations. Indicates successful compromise and data theft.',
        'indicators': ['Large data transfers', 'Unusual destination IPs', 'Non-standard protocols', 'Encrypted/obfuscated traffic'],
        'mitigation': 'Data loss prevention, network monitoring, incident response'
    },
    'Web Attack – Brute Force': {
        'name': 'Web Application Brute Force Attack',
        'category': 'Web Attack',
        'risk_level': 'High',
        'description': 'Automated brute force attack against web application attempting to guess valid credentials through repeated login attempts.',
        'indicators': ['Multiple failed login attempts', 'High request frequency', 'Similar request patterns', 'HTTP 401/403 responses'],
        'mitigation': 'Account lockout policies, CAPTCHA, WAF, rate limiting'
    },
    'Web Attack – SQL Injection': {
        'name': 'SQL Injection Attack',
        'category': 'Web Attack',
        'risk_level': 'Critical',
        'description': 'Injection of malicious SQL code into web application input fields to manipulate database queries and access unauthorized data.',
        'indicators': ['SQL keywords in HTTP parameters', 'Special characters in queries', 'Database error messages', 'Unusual query patterns'],
        'mitigation': 'Input validation, parameterized queries, WAF rules, security testing'
    },
    'Web Attack – XSS': {
        'name': 'Cross-Site Scripting (XSS) Attack',
        'category': 'Web Attack',
        'risk_level': 'High',
        'description': 'Cross-Site Scripting attack injecting malicious scripts into web pages to steal session tokens, credentials, or perform actions on behalf of users.',
        'indicators': ['JavaScript code in parameters', 'Script tags in requests', 'Encoded payloads', 'Reflected content in responses'],
        'mitigation': 'Input/output encoding, Content Security Policy, WAF, security headers'
    },
    'FTP-Patator': {
        'name': 'FTP Brute Force Attack',
        'category': 'Brute Force',
        'risk_level': 'High',
        'description': 'Automated brute force attack against FTP (File Transfer Protocol) servers attempting to guess valid credentials.',
        'indicators': ['Multiple FTP connection attempts', 'Failed authentication', 'Port 21 traffic', 'High connection frequency'],
        'mitigation': 'Strong password policies, account lockout, disable unnecessary FTP, use SFTP'
    },
    'SSH-Patator': {
        'name': 'SSH Brute Force Attack',
        'category': 'Brute Force',
        'risk_level': 'High',
        'description': 'Automated brute force attack against SSH (Secure Shell) servers attempting to compromise remote access credentials.',
        'indicators': ['Multiple SSH connection attempts', 'Failed key exchanges', 'Port 22 traffic', 'High connection rate from single source'],
        'mitigation': 'SSH key authentication, strong passwords, fail2ban, firewall rules'
    },
    'DoS GoldenEye': {
        'name': 'DoS GoldenEye Attack',
        'category': 'Denial of Service',
        'risk_level': 'High',
        'description': 'Layer 7 Denial of Service attack using GoldenEye tool to exhaust web server resources through HTTP connections.',
        'indicators': ['High HTTP request volume', 'Low packet size', 'Connection exhaustion', 'Single source origin'],
        'mitigation': 'Rate limiting, connection limits, WAF, reverse proxy'
    },
    'DoS Hulk': {
        'name': 'DoS Hulk Attack',
        'category': 'Denial of Service',
        'risk_level': 'High',
        'description': 'Layer 7 Denial of Service attack using Hulk tool generating high volume of HTTP requests with varying headers.',
        'indicators': ['Very high HTTP request rate', 'Random headers', 'Cache bypass techniques', 'Single source'],
        'mitigation': 'Anti-DDoS service, connection limiting, rate limiting per IP'
    },
    'DoS Slowhttptest': {
        'name': 'DoS Slowhttptest Attack',
        'category': 'Denial of Service',
        'risk_level': 'High',
        'description': 'Slow HTTP attack that keeps connections open as long as possible to exhaust server resources and connection pools.',
        'indicators': ['Very long flow durations', 'Slow packet transmissions', 'Partial HTTP requests', 'Connection holding'],
        'mitigation': 'Connection timeouts, request limits, reverse proxy, WAF'
    },
    'DoS slowloris': {
        'name': 'DoS Slowloris Attack',
        'category': 'Denial of Service',
        'risk_level': 'High',
        'description': 'Slow Loris attack maintaining multiple connections open sending partial HTTP headers to exhaust server resources.',
        'indicators': ['Extended flow duration', 'Very low data rate', 'Incomplete HTTP requests', 'Connection persistence'],
        'mitigation': 'Request timeout, connection limits, module disabling, WAF'
    },
    'Heartbleed': {
        'name': 'Heartbleed Vulnerability Exploitation',
        'category': 'Vulnerability',
        'risk_level': 'Critical',
        'description': 'Exploitation of Heartbleed OpenSSL vulnerability (CVE-2014-0160) to leak sensitive data from server memory.',
        'indicators': ['TLS Heartbeat messages', 'Memory leakage patterns', 'Specific payload sizes', 'OpenSSL version detection'],
        'mitigation': 'Update OpenSSL, disable Heartbeat, network segmentation, monitoring'
    }
}

# ============================================================================
# EMBEDDING AND INDEXING FUNCTIONS
# ============================================================================

class ThreatEmbeddingManager:
    """Manages threat embeddings and FAISS indexing"""
    
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        """Initialize embedding model"""
        print(f"Loading embedding model: {model_name}")
        self.model_name_str = model_name
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        print(f"  - Embedding dimension: {self.embedding_dim}")
        self.index = None
        self.threat_metadata = []
        self.threat_ids = []
    
    def prepare_text_for_embedding(self, threat):
        """Create rich text representation of threat for embedding"""
        metadata = threat.get('threat_metadata', {})
        
        # Combine multiple text sources for richer embeddings
        text_parts = [
            metadata.get('description', ''),
            f"Category: {metadata.get('category', '')}",
            f"Risk Level: {metadata.get('risk_level', '')}",
            '. '.join(metadata.get('indicators', [])),
            metadata.get('mitigation', ''),
        ]
        
        # Add threat type
        threat_type = threat.get('threat_type', 'Unknown')
        text_parts.insert(0, f"Threat Type: {threat_type}")
        
        # Filter out empty parts and join
        text = '. '.join([p for p in text_parts if p])
        return text
    
    def generate_embeddings(self, threats, batch_size=32):
        """Generate embeddings for all threats"""
        print(f"\nGenerating embeddings for {len(threats)} threats...")
        
        texts = []
        self.threat_ids = []
        self.threat_metadata = []
        
        for threat in tqdm(threats, desc="Preparing text"):
            text = self.prepare_text_for_embedding(threat)
            texts.append(text)
            self.threat_ids.append(threat.get('id'))
            self.threat_metadata.append({
                'id': threat.get('id'),
                'threat_type': threat.get('threat_type'),
                'name': threat.get('threat_metadata', {}).get('name'),
                'risk_level': threat.get('threat_metadata', {}).get('risk_level'),
                'category': threat.get('threat_metadata', {}).get('category'),
            })
        
        # Generate embeddings in batches
        print(f"Computing embeddings (batch_size={batch_size})...")
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        return embeddings.astype('float32')
    
    def create_faiss_index(self, embeddings):
        """Create FAISS index from embeddings"""
        print(f"\nCreating FAISS index...")
        print(f"  - Embedding shape: {embeddings.shape}")
        
        # Create index
        self.index = faiss.IndexFlatL2(embeddings.shape[1])
        self.index.add(embeddings)
        
        print(f"  - Index created with {self.index.ntotal} vectors")
        return self.index
    
    def save_index(self, index_path='threat_index.faiss', metadata_path='threat_metadata.pkl'):
        """Save FAISS index and metadata to disk"""
        print(f"\nSaving index to disk...")
        
        # Save FAISS index
        faiss.write_index(self.index, str(index_path))
        print(f"  ✅ Index saved to: {index_path}")
        
        # Save metadata
        metadata = {
            'threat_ids': self.threat_ids,
            'threat_metadata': self.threat_metadata,
            'embedding_dim': self.embedding_dim,
            'model_name': self.model_name_str,
            'total_threats': len(self.threat_ids),
        }
        
        with open(metadata_path, 'wb') as f:
            pickle.dump(metadata, f)
        print(f"  ✅ Metadata saved to: {metadata_path}")
        
        return index_path, metadata_path
    
    @staticmethod
    def load_index(index_path='threat_index.faiss', metadata_path='threat_metadata.pkl'):
        """Load FAISS index and metadata from disk"""
        index = faiss.read_index(str(index_path))
        
        with open(metadata_path, 'rb') as f:
            metadata = pickle.load(f)
        
        return index, metadata
    
    def semantic_search(self, query, top_k=10):
        """Perform semantic search on threat database"""
        if self.index is None:
            raise ValueError("Index not created. Run create_faiss_index first.")
        
        # Embed query
        query_embedding = self.model.encode([query], convert_to_numpy=True).astype('float32')
        
        # Search
        distances, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))
        
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx != -1:  # Valid result
                results.append({
                    'rank': i + 1,
                    'distance': float(distance),
                    'similarity': float(1 / (1 + distance)),  # Convert distance to similarity
                    'threat_id': self.threat_ids[idx],
                    'metadata': self.threat_metadata[idx]
                })
        
        return results

# ============================================================================
# MAIN EMBEDDING PIPELINE
# ============================================================================

def main():
    print("=" * 80)
    print("Smart Cyber Threat Analyzer - Day 3: Embeddings & FAISS")
    print("=" * 80)
    
    # Check if processed_threats.json exists
    threats_file = Path('processed_threats.json')
    if not threats_file.exists():
        print("Error: processed_threats.json not found!")
        print("Please run Day 2 pipeline first to generate threat data.")
        return
    
    print(f"\n✅ Loading threat data from {threats_file}")
    with open(threats_file, 'r') as f:
        data = json.load(f)
    
    threats = data.get('threats', [])
    print(f"   - Loaded {len(threats)} threat records")
    print(f"   - Threat types: {len(data.get('threat_descriptions', {}))}")
    
    # Initialize embedding manager
    manager = ThreatEmbeddingManager()
    
    # Generate embeddings
    embeddings = manager.generate_embeddings(threats, batch_size=32)
    print(f"\n✅ Generated embeddings: shape={embeddings.shape}")
    
    # Create FAISS index
    manager.create_faiss_index(embeddings)
    
    # Save index and metadata
    index_file, meta_file = manager.save_index()
    
    print("\n" + "=" * 80)
    print("SEMANTIC SEARCH EXAMPLES")
    print("=" * 80)
    
    # Test semantic search with example queries
    test_queries = [
        "DDoS attack overwhelming server resources",
        "SQL injection web attack",
        "SSH brute force credential guessing",
        "Network reconnaissance port scanning",
        "Normal legitimate traffic"
    ]
    
    print("\nTesting semantic search functionality...\n")
    
    for query in test_queries:
        print(f"Query: '{query}'")
        results = manager.semantic_search(query, top_k=3)
        print(f"Results: {len(results)} threats found\n")
        
        for result in results:
            meta = result['metadata']
            print(f"  [{result['rank']}] {meta['name']} (Similarity: {result['similarity']:.3f})")
            print(f"       Type: {meta['threat_type']} | Risk: {meta['risk_level']}")
        print()
    
    print("=" * 80)
    print("EMBEDDING PIPELINE COMPLETE!")
    print("=" * 80)
    print(f"\nGenerated Resources:")
    print(f"  ✅ {index_file}: FAISS vector index ({embeddings.shape[0]} vectors)")
    print(f"  ✅ {meta_file}: Threat metadata and mapping")
    print(f"  ✅ {threats_file}: Processed threat records")
    print(f"\nEmbedding Model: all-MiniLM-L6-v2")
    print(f"Embedding Dimension: {manager.embedding_dim}")
    print(f"Total Threat Records: {len(threats)}")
    print(f"\n" + "=" * 80)
    print("Ready for Day 4: RAG Generation and Response")
    print("=" * 80)

if __name__ == '__main__':
    main()
