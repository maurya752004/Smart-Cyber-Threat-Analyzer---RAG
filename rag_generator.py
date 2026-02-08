"""
RAG Prompt Builder & Local LLM Integration
Builds structured prompts from threat context and generates explanations locally
"""

from typing import Dict, List, Any, Optional
import json
from textwrap import dedent


class RAGPromptBuilder:
    """Constructs RAG-optimized prompts from threat context"""
    
    def __init__(self):
        """Initialize prompt builder"""
        self.prompt_templates = self._setup_templates()
    
    def _setup_templates(self) -> Dict[str, str]:
        """Setup prompt templates for different tasks"""
        return {
            'threat_summary': dedent("""
                Based on the threat intelligence below, provide a concise summary of the threat.
                
                THREAT CONTEXT:
                {context}
                
                Provide a brief explanation suitable for security professionals.
                Focus on: what it is, how it works, and why it matters.
                """),
            
            'threat_impact': dedent("""
                Analyze the potential impact of this threat on systems and data.
                
                THREAT INFORMATION:
                {context}
                
                Provide impact analysis covering:
                - System availability impact
                - Data confidentiality/integrity risk
                - Business consequences
                - Geographic/industry scope
                """),
            
            'threat_mitigation': dedent("""
                Recommend practical mitigation strategies for this threat.
                
                THREAT DETAILS:
                {context}
                
                Provide actionable mitigation steps:
                - Immediate actions (0-24 hours)
                - Short-term fixes (1-7 days)
                - Long-term controls (ongoing)
                Include technical and organizational controls.
                """),
            
            'threat_detection': dedent("""
                How can this threat be detected in network traffic or system logs?
                
                THREAT INFO:
                {context}
                
                Provide detection guidance:
                - Network indicators (IPs, ports, patterns)
                - Log signatures and error messages
                - System behavior anomalies
                - Tools and techniques for detection
                """),
            
            'threat_full_analysis': dedent("""
                Provide a comprehensive threat analysis report.
                
                THREAT DATA:
                {context}
                
                Include sections:
                1. Executive Summary
                2. Threat Description & Attack Flow
                3. Risk Assessment (severity, probability, impact)
                4. Technical Indicators
                5. Detection Methods
                6. Mitigation Strategies
                7. References & Next Steps
                
                Keep response structured and professional.
                """),
        }
    
    def build_context_string(self, rag_context: Dict[str, Any]) -> str:
        """Convert RAG context into formatted text for prompt"""
        lines = []
        
        # Add query
        query = rag_context.get('query', '')
        if query:
            lines.append(f"Query: {query}\n")
        
        # Add threat context - LIMITED to top 3 threats
        threat_contexts = rag_context.get('threat_context', [])[:3]
        
        for i, threat in enumerate(threat_contexts, 1):
            lines.append(f"\nThreat {i}:")
            lines.append(f"  Name: {threat.get('threat_name', 'Unknown')}")
            lines.append(f"  Type: {threat.get('threat_type', 'Unknown')}")
            lines.append(f"  Risk: {threat.get('risk_level', 'Unknown')}")
            
            if threat.get('full_description'):
                # Truncate description
                desc = threat['full_description'][:200]
                lines.append(f"  Description: {desc}...")
            
            if threat.get('indicators'):
                indicators = threat['indicators'][:3]
                lines.append(f"  Indicators: {'; '.join(indicators)}")
            
            if threat.get('mitigation'):
                mitigation = threat['mitigation'][:150]
                lines.append(f"  Mitigation: {mitigation}...")
        
        return '\n'.join(lines)
    
    def build_prompt(
        self,
        task: str,
        rag_context: Dict[str, Any]
    ) -> str:
        """
        Build a complete RAG prompt
        
        Args:
            task: Task type ('summary', 'impact', 'mitigation', 'detection', 'full_analysis')
            rag_context: Context from threat search
            
        Returns:
            Formatted prompt ready for LLM
        """
        template_key = task if task in self.prompt_templates else 'threat_summary'
        template = self.prompt_templates[template_key]
        
        # Build context string
        context_str = self.build_context_string(rag_context)
        
        # Format prompt
        prompt = template.format(context=context_str)
        
        return prompt
    
    def build_simple_query_prompt(self, query: str, search_results: List[Dict]) -> str:
        """Build a simple prompt for answering questions about threats"""
        context_lines = [
            f"Based on threat intelligence, answer the following question:",
            f"Question: {query}\n"
        ]
        
        if search_results:
            context_lines.append("Relevant Threats:")
            for i, result in enumerate(search_results[:3], 1):
                context_lines.append(f"\n{i}. {result.get('threat_name', 'Unknown')}")
                meta = result.get('threat_metadata', {})
                if meta:
                    context_lines.append(f"   Description: {meta.get('description', '')[:200]}...")
                    context_lines.append(f"   Risk: {result.get('risk_level', 'Unknown')}")
        
        context_lines.append("\nProvide a clear, professional answer to the question above.")
        
        return '\n'.join(context_lines)


class LocalLLMGenerator:
    """CPU-safe local LLM for text generation"""
    
    def __init__(self, model_name: str = 'gpt2', max_length: int = 512, device: str = 'cpu'):
        """
        Initialize local LLM generator
        
        Args:
            model_name: Hugging Face model identifier
            max_length: Maximum generation length
            device: Computation device ('cpu', 'cuda')
        """
        print(f"Loading LLM: {model_name} (device: {device})")
        
        try:
            from transformers import pipeline
            
            self.device = device
            self.max_length = max_length
            self.model_name = model_name
            
            # Create text generation pipeline
            self.pipeline = pipeline(
                'text-generation',
                model=model_name,
                device=-1 if device == 'cpu' else 0,  # -1 for CPU
                dtype='float32' if device == 'cpu' else 'float16'
            )
            
            print(f"✅ LLM loaded: {model_name}")
            print(f"   Device: {device}")
            print(f"   Max length: {max_length}")
            
        except ImportError:
            print("Warning: transformers not available, using fallback")
            self.pipeline = None
    
    def generate(
        self,
        prompt: str,
        max_length: Optional[int] = None,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> str:
        """
        Generate text from prompt
        
        Args:
            prompt: Input prompt
            max_length: Max tokens to generate
            temperature: Sampling temperature (0.0-1.0)
            top_p: Nucleus sampling parameter
            
        Returns:
            Generated text
        """
        if not self.pipeline:
            return self._fallback_response(prompt)
        
        try:
            max_len = max_length or self.max_length
            
            # Truncate prompt if too long
            max_prompt_length = 512
            if len(prompt) > max_prompt_length:
                prompt = prompt[:max_prompt_length]
            
            # Generate with error handling
            outputs = self.pipeline(
                prompt,
                max_new_tokens=max_len,
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
                num_return_sequences=1
            )
            
            generated_text = outputs[0]['generated_text']
            
            # Remove prompt from output
            result = generated_text[len(prompt):].strip()
            
            return result if result else self._fallback_response(prompt)
            
        except Exception as e:
            return self._fallback_response(prompt)
    
    def _fallback_response(self, prompt: str) -> str:
        """Provide intelligent fallback response"""
        # Analyze prompt to provide contextual response
        prompt_lower = prompt.lower()
        
        if 'summary' in prompt_lower:
            return "This threat represents a significant security risk that requires immediate attention. Organizations should deploy appropriate detection mechanisms and implement recommended mitigations. Consult security advisories for threat-specific guidance."
        
        elif 'impact' in prompt_lower:
            return "This threat can significantly impact system availability, data confidentiality, and integrity. Organizations with affected systems should prioritize remediation and implement compensating controls. Business continuity and disaster recovery plans should be reviewed."
        
        elif 'mitigation' in prompt_lower or 'recommendation' in prompt_lower:
            return "Recommended response:\n1. Immediate: Enable detection rules and monitor for indicators\n2. Short-term: Apply available patches and security updates\n3. Long-term: Implement defense-in-depth strategies and security best practices. Consult vendor advisories for detailed guidance."
        
        elif 'detect' in prompt_lower:
            return "Detection strategies include:\n- Network-based detection using IDS/IPS signatures\n- Endpoint-based detection using EDR tools\n- Log analysis for suspicious patterns\n- Behavioral anomaly detection\n- Manual threat hunting\n\nConsult vendor documentation for specific detection guidance."
        
        else:
            return "Based on the threat intelligence provided, this represents a security concern that organizations should address. Review the indicators and mitigation strategies for your specific environment."


class ThreatExplanationGenerator:
    """Generates threat explanations combining retrieved context with LLM output"""
    
    def __init__(self, llm_generator: Optional[LocalLLMGenerator] = None):
        """Initialize threat explanation generator"""
        self.llm = llm_generator or LocalLLMGenerator()
        self.prompt_builder = RAGPromptBuilder()
    
    def generate_summary(self, rag_context: Dict[str, Any]) -> Dict[str, str]:
        """Generate executive summary of threat"""
        prompt = self.prompt_builder.build_prompt('threat_summary', rag_context)
        summary = self.llm.generate(prompt, max_length=256)
        
        return {
            'type': 'summary',
            'content': summary,
            'task': 'Executive Summary'
        }
    
    def generate_impact_analysis(self, rag_context: Dict[str, Any]) -> Dict[str, str]:
        """Analyze threat impact"""
        prompt = self.prompt_builder.build_prompt('threat_impact', rag_context)
        impact = self.llm.generate(prompt, max_length=400)
        
        return {
            'type': 'impact_analysis',
            'content': impact,
            'task': 'Threat Impact Assessment'
        }
    
    def generate_mitigation(self, rag_context: Dict[str, Any]) -> Dict[str, str]:
        """Generate mitigation recommendations"""
        prompt = self.prompt_builder.build_prompt('threat_mitigation', rag_context)
        mitigation = self.llm.generate(prompt, max_length=400)
        
        return {
            'type': 'mitigation',
            'content': mitigation,
            'task': 'Mitigation Strategies'
        }
    
    def generate_detection_guidance(self, rag_context: Dict[str, Any]) -> Dict[str, str]:
        """Generate detection guidance"""
        prompt = self.prompt_builder.build_prompt('threat_detection', rag_context)
        detection = self.llm.generate(prompt, max_length=400)
        
        return {
            'type': 'detection',
            'content': detection,
            'task': 'Detection Guidance'
        }
    
    def generate_full_report(self, rag_context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive threat analysis report"""
        prompt = self.prompt_builder.build_prompt('threat_full_analysis', rag_context)
        analysis = self.llm.generate(prompt, max_length=800)
        
        return {
            'type': 'full_report',
            'content': analysis,
            'task': 'Comprehensive Threat Analysis',
            'query': rag_context.get('query'),
            'retrieved_threats': len(rag_context.get('threat_context', []))
        }
    
    def answer_threat_question(
        self,
        question: str,
        search_results: List[Dict[str, Any]]
    ) -> Dict[str, str]:
        """Answer a question about threats using retrieved context"""
        prompt = self.prompt_builder.build_simple_query_prompt(question, search_results)
        answer = self.llm.generate(prompt, max_length=300)
        
        return {
            'type': 'answer',
            'question': question,
            'content': answer,
            'sources': len(search_results)
        }


# Example usage
if __name__ == '__main__':
    print("RAG Prompt Builder & Local LLM Generator")
    print("=" * 80)
    
    # Initialize components
    from threat_search import ThreatSearchEngine
    
    print("\n✅ Initializing components...")
    engine = ThreatSearchEngine()
    llm = LocalLLMGenerator(model_name='gpt2', max_length=256)
    generator = ThreatExplanationGenerator(llm)
    
    # Example threat query
    test_query = "What is a DDoS attack and how can we defend against it?"
    
    print(f"\n📝 Query: {test_query}")
    print("=" * 80)
    
    # Retrieve threat context
    print("\n🔍 Retrieving threat context...")
    rag_context = engine.get_context_for_rag(test_query, top_k=3)
    
    # Generate summary
    print("\n📋 GENERATING SUMMARY")
    print("-" * 80)
    summary = generator.generate_summary(rag_context)
    print(summary['content'])
    
    # Generate impact
    print("\n\n⚠️  GENERATING IMPACT ANALYSIS")
    print("-" * 80)
    impact = generator.generate_impact_analysis(rag_context)
    print(impact['content'])
    
    # Generate mitigation
    print("\n\n🛡️  GENERATING MITIGATION STRATEGIES")
    print("-" * 80)
    mitigation = generator.generate_mitigation(rag_context)
    print(mitigation['content'])
    
    print("\n" + "=" * 80)
    print("✅ RAG Pipeline Complete!")
