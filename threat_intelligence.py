"""
Smart Cyber Threat Analyzer - Day 4: RAG Generation & Offline Intelligence
Complete threat analysis system combining semantic search + local LLM
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from threat_search import ThreatSearchEngine
from rag_generator import (
    RAGPromptBuilder,
    LocalLLMGenerator,
    ThreatExplanationGenerator
)


class ThreatIntelligenceSystem:
    """Complete threat intelligence system with RAG generation"""
    
    def __init__(self, use_llm: bool = True, llm_model: str = 'gpt2'):
        """
        Initialize threat intelligence system
        
        Args:
            use_llm: Whether to use LLM for generation
            llm_model: LLM model to use
        """
        print("=" * 80)
        print("Smart Cyber Threat Analyzer - Day 4: RAG Intelligence System")
        print("=" * 80)
        
        print("\n⚙️  Initializing components...")
        
        # Initialize threat search engine
        self.search_engine = ThreatSearchEngine()
        print("✅ Threat Search Engine initialized")
        
        # Initialize LLM and generators
        if use_llm:
            self.llm = LocalLLMGenerator(model_name=llm_model, device='cpu')
            self.generator = ThreatExplanationGenerator(self.llm)
            print("✅ RAG Generator initialized")
        else:
            self.llm = None
            self.generator = ThreatExplanationGenerator()
            print("✅ Fallback Generator initialized")
        
        self.prompt_builder = RAGPromptBuilder()
        print("✅ Prompt Builder initialized")
    
    def analyze_threat_query(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Comprehensive threat analysis for a query
        Returns multi-faceted analysis combining retrieval and generation
        
        Args:
            query: User question or threat query
            top_k: Number of relevant threats to retrieve
            
        Returns:
            Complete analysis report
        """
        print(f"\n{'=' * 80}")
        print(f"📋 THREAT ANALYSIS: {query}")
        print(f"{'=' * 80}")
        
        # Step 1: Retrieve relevant threats
        print("\n[Step 1/4] Retrieving relevant threats...")
        rag_context = self.search_engine.get_context_for_rag(query, top_k=top_k)
        threat_count = len(rag_context.get('threat_context', []))
        print(f"✅ Retrieved {threat_count} relevant threats")
        
        # Step 2: Generate summary
        print("\n[Step 2/4] Generating executive summary...")
        summary = self.generator.generate_summary(rag_context)
        print("✅ Summary generated")
        
        # Step 3: Generate impact analysis
        print("\n[Step 3/4] Analyzing threat impact...")
        impact = self.generator.generate_impact_analysis(rag_context)
        print("✅ Impact analysis generated")
        
        # Step 4: Generate mitigation
        print("\n[Step 4/4] Generating mitigation strategies...")
        mitigation = self.generator.generate_mitigation(rag_context)
        print("✅ Mitigation strategies generated")
        
        # Compile report
        report = {
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'retrieved_threats': threat_count,
            'threat_sources': [
                {
                    'name': t['threat_name'],
                    'type': t['threat_type'],
                    'risk': t['risk_level'],
                    'similarity': t.get('similarity', 0)
                }
                for t in rag_context.get('threat_context', [])
            ],
            'analysis': {
                'summary': summary['content'],
                'impact': impact['content'],
                'mitigation': mitigation['content']
            }
        }
        
        return report
    
    def format_report(self, report: Dict[str, Any]) -> str:
        """Format analysis report as readable text"""
        lines = []
        
        lines.append("=" * 80)
        lines.append("THREAT INTELLIGENCE ANALYSIS REPORT")
        lines.append("=" * 80)
        
        # Header
        lines.append(f"\n📋 Query: {report['query']}")
        lines.append(f"🕐 Generated: {report['timestamp']}")
        lines.append(f"🎯 Relevant Threats Found: {report['retrieved_threats']}")
        
        # Threat sources
        lines.append("\n" + "-" * 80)
        lines.append("THREAT SOURCES (Retrieved from Database)")
        lines.append("-" * 80)
        
        for i, threat in enumerate(report['threat_sources'], 1):
            lines.append(f"\n{i}. {threat['name']}")
            lines.append(f"   • Type: {threat['type']}")
            lines.append(f"   • Risk Level: {threat['risk']}")
            lines.append(f"   • Relevance Score: {threat['similarity']:.2%}")
        
        # Analysis sections
        analysis = report['analysis']
        
        lines.append("\n" + "=" * 80)
        lines.append("📋 EXECUTIVE SUMMARY")
        lines.append("=" * 80)
        lines.append(f"\n{analysis['summary']}")
        
        lines.append("\n" + "=" * 80)
        lines.append("⚠️  THREAT IMPACT ASSESSMENT")
        lines.append("=" * 80)
        lines.append(f"\n{analysis['impact']}")
        
        lines.append("\n" + "=" * 80)
        lines.append("🛡️  MITIGATION STRATEGIES")
        lines.append("=" * 80)
        lines.append(f"\n{analysis['mitigation']}")
        
        # Footer
        lines.append("\n" + "=" * 80)
        lines.append("END OF REPORT")
        lines.append("=" * 80)
        
        return '\n'.join(lines)
    
    def save_report(self, report: Dict[str, Any], filename: str) -> str:
        """Save analysis report to file"""
        formatted = self.format_report(report)
        
        output_file = Path(filename)
        with open(output_file, 'w') as f:
            f.write(formatted)
        
        print(f"\n✅ Report saved to: {output_file}")
        return str(output_file)
    
    def interactive_analysis(self) -> None:
        """Run interactive threat analysis session"""
        print("\n" + "=" * 80)
        print("💬 INTERACTIVE THREAT ANALYSIS MODE")
        print("=" * 80)
        print("Enter threat queries or questions (type 'quit' to exit)\n")
        
        while True:
            try:
                query = input("\n🔍 Threat Query: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("\n✅ Analysis session ended. Thank you!")
                    break
                
                if not query:
                    continue
                
                # Analyze
                report = self.analyze_threat_query(query, top_k=3)
                
                # Display
                formatted = self.format_report(report)
                print("\n" + formatted)
                
                # Save option
                save = input("\n💾 Save report? (y/n): ").strip().lower()
                if save == 'y':
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"threat_report_{timestamp}.txt"
                    self.save_report(report, filename)
                
            except KeyboardInterrupt:
                print("\n\n✅ Analysis session ended.")
                break
            except Exception as e:
                print(f"❌ Error: {e}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Smart Cyber Threat Analyzer - Day 4 RAG Intelligence"
    )
    parser.add_argument(
        'query',
        nargs='?',
        help="Threat query or question"
    )
    parser.add_argument(
        '--interactive',
        '-i',
        action='store_true',
        help="Run interactive analysis mode"
    )
    parser.add_argument(
        '--output',
        '-o',
        help="Save report to file"
    )
    parser.add_argument(
        '--no-llm',
        action='store_true',
        help="Use fallback generator instead of LLM"
    )
    parser.add_argument(
        '--model',
        default='gpt2',
        help="LLM model to use (default: gpt2)"
    )
    
    args = parser.parse_args()
    
    # Initialize system
    system = ThreatIntelligenceSystem(
        use_llm=not args.no_llm,
        llm_model=args.model
    )
    
    # Run modes
    if args.interactive:
        system.interactive_analysis()
    elif args.query:
        report = system.analyze_threat_query(args.query, top_k=5)
        
        # Display report
        formatted = system.format_report(report)
        print("\n" + formatted)
        
        # Save if requested
        if args.output:
            system.save_report(report, args.output)
    else:
        # Demo mode
        print("\n" + "=" * 80)
        print("DEMO MODE - SAMPLE THREAT ANALYSIS")
        print("=" * 80)
        
        demo_queries = [
            "What is a DDoS attack?",
            "How can we detect SSH brute force attacks?",
            "What are the consequences of data infiltration?",
        ]
        
        for demo_query in demo_queries[:1]:  # Run first demo only
            report = system.analyze_threat_query(demo_query, top_k=3)
            formatted = system.format_report(report)
            print("\n" + formatted)
            print("\n\n💡 Tip: Run with --interactive mode or provide a query for analysis")


if __name__ == '__main__':
    main()
