"""
Variance Generator for Enterprise RAG Testing
Generates semantic query variations for robust test coverage
"""

from typing import List, Dict, Any
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ollama_client import get_ollama_client


class VarianceGenerator:
    """
    Generates semantic variations of test queries for comprehensive RAG validation
    
    Enterprise Testing Approach:
    - One test case → Multiple query variances
    - Tests semantic understanding, not just exact matches
    - Validates retrieval consistency across paraphrasing
    """
    
    def __init__(self, model: str = "phi3"):
        """
        Initialize variance generator
        
        Args:
            model: Ollama model for variance generation
        """
        self.llm = get_ollama_client(model)
    
    def generate_variances(self, 
                          base_query: str, 
                          count: int = 5,
                          test_category: str = "") -> List[Dict[str, Any]]:
        """
        Generate semantic variations of a base query
        
        Args:
            base_query: Original test query
            count: Number of variances to generate
            test_category: Category context for better variances
            
        Returns:
            List of variance dictionaries with query and metadata
        """
        prompt = f"""Generate {count} semantic variations of this query for RAG system testing.

**Base Query**: {base_query}
**Test Category**: {test_category or 'General'}

**Requirements**:
1. Each variation must ask the SAME thing using different wording
2. Include paraphrases, reformulations, and contextual variations
3. Maintain the same intent and expected information
4. Use natural, realistic user language
5. Vary sentence structure and terminology

**Examples**:
Base: "What is software testing?"
Variations:
- "Explain software testing"
- "Define software validation process"
- "Why do we need software testing?"
- "What are the purposes of QA testing?"
- "How does software testing work?"

Return ONLY a JSON array:
[
  {{"variance_id": "V1", "query": "first variation"}},
  {{"variance_id": "V2", "query": "second variation"}},
  ...
]

Generate {count} variations now:"""

        try:
            response = self.llm.generate(prompt, temperature=0.8, timeout=90)  # ⚡ Increased for variance gen
            
            # Extract JSON from response
            import json
            import re
            
            # Find JSON array in response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                variances_data = json.loads(json_match.group())
                
                # Ensure each has required fields
                variances = []
                for i, var in enumerate(variances_data):
                    if isinstance(var, dict) and 'query' in var:
                        variances.append({
                            "variance_id": var.get('variance_id', f'V{i+1}'),
                            "query": var['query'],
                            "base_query": base_query,
                            "generation_method": "semantic"
                        })
                    elif isinstance(var, str):
                        # Handle case where only strings are returned
                        variances.append({
                            "variance_id": f'V{i+1}',
                            "query": var,
                            "base_query": base_query,
                            "generation_method": "semantic"
                        })
                
                return variances[:count]
            else:
                # Fallback: manual variations
                return self._generate_fallback_variances(base_query, count)
                
        except Exception as e:
            print(f"[VARIANCE ERROR] {str(e)}")
            return self._generate_fallback_variances(base_query, count)
    
    def _generate_fallback_variances(self, base_query: str, count: int) -> List[Dict[str, Any]]:
        """
        Generate simple rule-based variances as fallback
        
        Args:
            base_query: Original query
            count: Number of variances
            
        Returns:
            List of variance dictionaries
        """
        variances = [
            {
                "variance_id": "V1",
                "query": base_query,  # Original
                "base_query": base_query,
                "generation_method": "original"
            }
        ]
        
        # Simple transformations
        transformations = [
            lambda q: f"Explain {q.replace('What is', '').replace('?', '')}",
            lambda q: f"Define {q.replace('What is', '').replace('?', '')}",
            lambda q: f"Tell me about {q.replace('What is', '').replace('?', '')}",
            lambda q: f"Can you describe {q.replace('What is', '').replace('?', '')}",
        ]
        
        for i, transform in enumerate(transformations[:count-1], start=2):
            try:
                variances.append({
                    "variance_id": f"V{i}",
                    "query": transform(base_query),
                    "base_query": base_query,
                    "generation_method": "rule-based"
                })
            except:
                continue
        
        return variances[:count]
    
    def generate_expected_output(self, 
                                variance_query: str,
                                base_expected: str,
                                context: str = "") -> str:
        """
        Generate expected output specific to a variance query
        
        Args:
            variance_query: The variance query
            base_expected: Expected output from original test case
            context: Document context if available
            
        Returns:
            Expected output adapted for this variance
        """
        prompt = f"""Generate expected output for this RAG query variation.

**Query**: {variance_query}
**Base Expected Output**: {base_expected}
**Context**: {context[:500] if context else 'Not provided'}

Generate an expected output that:
1. Maintains the same core information as base expected
2. Adapts phrasing to match the query variation
3. Remains semantically equivalent
4. Includes key facts that should be retrieved

Return only the expected output text:"""

        try:
            return self.llm.generate(prompt, temperature=0.3, timeout=60)  # ⚡ Increased for expected output
        except Exception as e:
            print(f"[VARIANCE EXPECTED ERROR] {str(e)}")
            return base_expected  # Fallback to original


# Convenience functions
_generator_instance = None

def get_variance_generator(model: str = "phi3") -> VarianceGenerator:
    """Get or create variance generator instance"""
    global _generator_instance
    if _generator_instance is None:
        _generator_instance = VarianceGenerator(model)
    return _generator_instance


if __name__ == "__main__":
    # Test the variance generator
    generator = VarianceGenerator()
    
    test_query = "What is software testing?"
    print(f"\n🔍 Generating variances for: {test_query}\n")
    
    variances = generator.generate_variances(test_query, count=5, test_category="Software Quality")
    
    for variance in variances:
        print(f"{variance['variance_id']}: {variance['query']}")
