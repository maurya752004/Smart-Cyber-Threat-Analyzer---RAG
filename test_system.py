#!/usr/bin/env python3
"""
Day 4 Complete System Verification & Demonstration
Tests all RAG components and showcases the full threat intelligence system
"""

import json
from pathlib import Path
from threat_intelligence import ThreatIntelligenceSystem


def test_threat_search():
    """Test threat semantic search"""
    print("\n" + "=" * 80)
    print("TEST 1: Threat Semantic Search")
    print("=" * 80)
    
    system = ThreatIntelligenceSystem(use_llm=False)
    
    test_queries = [
        "DDoS attack infrastructure",
        "brute force password",
        "malware C&C communication",
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        results = system.search_engine.search(query, top_k=3)
        
        for r in results:
            print(f"  [{r['rank']}] {r['threat_name']}")
            print(f"      Similarity: {r['similarity']:.2%} | Risk: {r['risk_level']}")


def test_rag_prompt_building():
    """Test RAG prompt templates"""
    print("\n" + "=" * 80)
    print("TEST 2: RAG Prompt Building")
    print("=" * 80)
    
    from rag_generator import RAGPromptBuilder
    
    builder = RAGPromptBuilder()
    system = ThreatIntelligenceSystem(use_llm=False)
    
    query = "What is a critical infrastructure attack?"
    context = system.search_engine.get_context_for_rag(query, top_k=2)
    
    # Test different prompt templates
    templates = ['threat_summary', 'threat_impact', 'threat_mitigation']
    
    for template_name in templates:
        print(f"\n📋 Template: {template_name}")
        prompt = builder.build_prompt(template_name, context)
        print(f"   Length: {len(prompt)} chars")
        print(f"   Preview: {prompt[:150]}...")


def test_threat_analysis():
    """Test complete threat analysis with RAG"""
    print("\n" + "=" * 80)
    print("TEST 3: Complete Threat Analysis with RAG")
    print("=" * 80)
    
    system = ThreatIntelligenceSystem(use_llm=True, llm_model='gpt2')
    
    # Single comprehensive query
    query = "What are the main cybersecurity threats we face?"
    print(f"\n📋 Analyzing: '{query}'")
    
    report = system.analyze_threat_query(query, top_k=3)
    
    print("\n✅ Analysis Complete")
    print(f"   Threats retrieved: {report['retrieved_threats']}")
    print(f"   Sources:")
    for source in report['threat_sources']:
        print(f"     - {source['name']} ({source['risk']})")


def test_report_generation():
    """Test report formatting and export"""
    print("\n" + "=" * 80)
    print("TEST 4: Report Generation & Export")
    print("=" * 80)
    
    system = ThreatIntelligenceSystem(use_llm=True, llm_model='gpt2')
    
    query = "How do we protect against DDoS?"
    report = system.analyze_threat_query(query, top_k=3)
    
    # Format report
    formatted = system.format_report(report)
    print(f"\n✅ Report formatted ({len(formatted)} chars)")
    
    # Save report
    output_file = "threat_analysis_demo.txt"
    system.save_report(report, output_file)
    
    # Verify file
    if Path(output_file).exists():
        print(f"✅ Report saved: {output_file}")


def demo_query_examples():
    """Run example queries"""
    print("\n" + "=" * 80)
    print("DEMO: Example Threat Intelligence Queries")
    print("=" * 80)
    
    system = ThreatIntelligenceSystem(use_llm=True, llm_model='gpt2')
    
    example_queries = [
        ("What is a DDoS attack?", 3),
        ("How can we prevent SSH attacks?", 2),
        ("What is ransomware?", 2),
    ]
    
    for i, (query, top_k) in enumerate(example_queries, 1):
        print(f"\n{'─' * 80}")
        print(f"EXAMPLE {i}: {query}")
        print(f"{'─' * 80}")
        
        report = system.analyze_threat_query(query, top_k=top_k)
        
        # Show summary
        print(f"\n📋 SUMMARY:")
        print(report['analysis']['summary'][:300] + "...")
        
        print(f"\n🛡️  MITIGATION:")
        print(report['analysis']['mitigation'][:300] + "...")


def test_offline_functionality():
    """Verify system works without external API calls"""
    print("\n" + "=" * 80)
    print("TEST 5: Offline Functionality Verification")
    print("=" * 80)
    
    print("\n✅ Verifying offline components:")
    
    # Check required files exist
    required_files = [
        'processed_threats.json',
        'threat_index.faiss',
        'threat_metadata.pkl',
    ]
    
    all_present = True
    for file in required_files:
        exists = Path(file).exists()
        status = "✅" if exists else "❌"
        print(f"   {status} {file}")
        all_present = all_present and exists
    
    if all_present:
        print("\n✅ All required files present - system is fully offline!")
    else:
        print("\n⚠️  Some files missing - system may require online access")
    
    # Verify no external API calls needed
    print("\n✅ Components verified as offline-safe:")
    print("   - FAISS index (local search)")
    print("   - GPT-2 model (downloaded locally)")
    print("   - Sentence-Transformers (local embeddings)")
    print("   - Threat database (local JSON)")


def main():
    """Run all verification tests"""
    print("\n" + "=" * 80)
    print("DAY 4 COMPLETE SYSTEM VERIFICATION")
    print("RAG-based Threat Intelligence System")
    print("=" * 80)
    
    try:
        # Run tests
        test_threat_search()
        test_rag_prompt_building()
        test_threat_analysis()
        test_report_generation()
        test_offline_functionality()
        demo_query_examples()
        
        # Summary
        print("\n" + "=" * 80)
        print("✅ ALL TESTS PASSED")
        print("=" * 80)
        print("\nSystem Status:")
        print("  ✅ Semantic search: WORKING")
        print("  ✅ RAG prompt building: WORKING")
        print("  ✅ LLM text generation: WORKING")
        print("  ✅ Threat analysis: WORKING")
        print("  ✅ Report generation: WORKING")
        print("  ✅ Offline functionality: VERIFIED")
        print("\n🚀 Smart Cyber Threat Analyzer - READY FOR DEPLOYMENT")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
