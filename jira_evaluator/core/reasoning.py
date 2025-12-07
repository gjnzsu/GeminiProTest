"""
Advanced reasoning capabilities for agents.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
import json
import re


@dataclass
class ReasoningStep:
    """A single step in a reasoning process."""
    
    step_number: int
    description: str
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    confidence: float = 1.0
    reasoning: str = ""


class ChainOfThought:
    """Chain-of-thought reasoning implementation."""
    
    def __init__(self, llm_provider: Optional[Any] = None):
        """
        Initialize chain-of-thought reasoning.
        
        Args:
            llm_provider: LLM provider for generation
        """
        self.llm_provider = llm_provider
        self.steps: List[ReasoningStep] = []
    
    def reason(
        self,
        problem: str,
        context: Dict[str, Any],
        num_steps: int = 3
    ) -> Dict[str, Any]:
        """
        Perform chain-of-thought reasoning.
        
        Args:
            problem: Problem to reason about
            context: Context information
            num_steps: Number of reasoning steps
            
        Returns:
            Reasoning result with steps
        """
        self.steps = []
        
        # Build chain-of-thought prompt
        prompt = self._build_cot_prompt(problem, context, num_steps)
        
        if self.llm_provider:
            # Use LLM for reasoning
            response = self.llm_provider.generate(prompt, temperature=0.7)
            steps = self._parse_cot_response(response)
            self.steps = steps
            
            return {
                "conclusion": self._extract_conclusion(response),
                "steps": [
                    {
                        "step": s.step_number,
                        "description": s.description,
                        "reasoning": s.reasoning,
                        "confidence": s.confidence
                    }
                    for s in steps
                ],
                "raw_response": response
            }
        else:
            # Fallback: simple structured reasoning
            return self._simple_reasoning(problem, context, num_steps)
    
    def _build_cot_prompt(
        self,
        problem: str,
        context: Dict[str, Any],
        num_steps: int
    ) -> str:
        """Build chain-of-thought prompt."""
        context_str = json.dumps(context, indent=2)
        
        return f"""Let's think through this step by step.

Problem: {problem}

Context:
{context_str}

Please provide {num_steps} clear reasoning steps, then a final conclusion.

Format your response as:
Step 1: [Your first thought]
Reasoning: [Why this is important]

Step 2: [Your second thought]
Reasoning: [Why this follows]

...

Conclusion: [Final answer based on the reasoning]
"""
    
    def _parse_cot_response(self, response: str) -> List[ReasoningStep]:
        """Parse chain-of-thought response into steps."""
        steps = []
        
        # Extract steps using regex
        step_pattern = r'Step (\d+):\s*(.+?)(?:\nReasoning:\s*(.+?))?(?=\nStep|\nConclusion:|$)'
        matches = re.finditer(step_pattern, response, re.DOTALL)
        
        for match in matches:
            step_num = int(match.group(1))
            description = match.group(2).strip()
            reasoning = match.group(3).strip() if match.group(3) else ""
            
            steps.append(ReasoningStep(
                step_number=step_num,
                description=description,
                input_data={},
                output_data={},
                reasoning=reasoning,
                confidence=0.8
            ))
        
        return steps
    
    def _extract_conclusion(self, response: str) -> str:
        """Extract conclusion from response."""
        conclusion_match = re.search(r'Conclusion:\s*(.+?)$', response, re.DOTALL)
        if conclusion_match:
            return conclusion_match.group(1).strip()
        return "No conclusion found"
    
    def _simple_reasoning(
        self,
        problem: str,
        context: Dict[str, Any],
        num_steps: int
    ) -> Dict[str, Any]:
        """Simple fallback reasoning without LLM."""
        steps = [
            ReasoningStep(
                step_number=i + 1,
                description=f"Analyzing aspect {i + 1} of the problem",
                input_data=context,
                output_data={},
                reasoning="Simple heuristic analysis"
            )
            for i in range(num_steps)
        ]
        
        self.steps = steps
        
        return {
            "conclusion": "Analysis complete (simple reasoning mode)",
            "steps": [
                {
                    "step": s.step_number,
                    "description": s.description,
                    "reasoning": s.reasoning,
                    "confidence": s.confidence
                }
                for s in steps
            ]
        }


class SelfReflection:
    """Self-reflection and critique mechanism."""
    
    def __init__(self, llm_provider: Optional[Any] = None):
        """
        Initialize self-reflection.
        
        Args:
            llm_provider: LLM provider for generation
        """
        self.llm_provider = llm_provider
    
    def reflect(
        self,
        original_task: str,
        agent_response: Dict[str, Any],
        criteria: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Reflect on an agent's response.
        
        Args:
            original_task: The original task
            agent_response: The agent's response
            criteria: Reflection criteria
            
        Returns:
            Reflection results
        """
        if criteria is None:
            criteria = [
                "completeness",
                "accuracy",
                "clarity",
                "actionability"
            ]
        
        if self.llm_provider:
            prompt = self._build_reflection_prompt(
                original_task,
                agent_response,
                criteria
            )
            
            response = self.llm_provider.generate(prompt, temperature=0.5)
            return self._parse_reflection(response, criteria)
        else:
            return self._simple_reflection(agent_response, criteria)
    
    def _build_reflection_prompt(
        self,
        task: str,
        response: Dict[str, Any],
        criteria: List[str]
    ) -> str:
        """Build reflection prompt."""
        response_str = json.dumps(response, indent=2)
        criteria_str = ", ".join(criteria)
        
        return f"""Please critically reflect on this response to evaluate its quality.

Original Task: {task}

Response:
{response_str}

Evaluate the response based on these criteria: {criteria_str}

For each criterion, provide:
1. A score from 0-10
2. Specific strengths
3. Specific weaknesses
4. Suggestions for improvement

Format as JSON:
{{
    "criterion_name": {{
        "score": 0-10,
        "strengths": ["strength 1", "strength 2"],
        "weaknesses": ["weakness 1", "weakness 2"],
        "improvements": ["suggestion 1", "suggestion 2"]
    }},
    ...
    "overall_assessment": "Brief overall assessment",
    "confidence_in_reflection": 0.0-1.0
}}
"""
    
    def _parse_reflection(
        self,
        response: str,
        criteria: List[str]
    ) -> Dict[str, Any]:
        """Parse reflection response."""
        try:
            # Try to extract JSON
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end > 0:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except Exception:
            pass
        
        # Fallback
        return self._simple_reflection({}, criteria)
    
    def _simple_reflection(
        self,
        response: Dict[str, Any],
        criteria: List[str]
    ) -> Dict[str, Any]:
        """Simple reflection without LLM."""
        reflection = {}
        
        for criterion in criteria:
            reflection[criterion] = {
                "score": 7,
                "strengths": ["Response provided"],
                "weaknesses": ["Could be more detailed"],
                "improvements": ["Add more specific examples"]
            }
        
        reflection["overall_assessment"] = "Adequate response"
        reflection["confidence_in_reflection"] = 0.6
        
        return reflection


class MultiPerspective:
    """Evaluate from multiple stakeholder perspectives."""
    
    def __init__(self, llm_provider: Optional[Any] = None):
        """
        Initialize multi-perspective analysis.
        
        Args:
            llm_provider: LLM provider for generation
        """
        self.llm_provider = llm_provider
        self.perspectives = [
            "product_owner",
            "developer",
            "tester",
            "business_stakeholder",
            "end_user"
        ]
    
    def analyze(
        self,
        item: Dict[str, Any],
        perspectives: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze from multiple perspectives.
        
        Args:
            item: Item to analyze
            perspectives: List of perspectives (uses default if None)
            
        Returns:
            Analysis from each perspective
        """
        perspectives = perspectives or self.perspectives
        results = {}
        
        for perspective in perspectives:
            results[perspective] = self._analyze_from_perspective(
                item,
                perspective
            )
        
        return {
            "perspectives": results,
            "synthesis": self._synthesize_perspectives(results)
        }
    
    def _analyze_from_perspective(
        self,
        item: Dict[str, Any],
        perspective: str
    ) -> Dict[str, Any]:
        """Analyze from a single perspective."""
        if self.llm_provider:
            prompt = f"""Analyze this backlog item from the perspective of a {perspective.replace('_', ' ')}:

{json.dumps(item, indent=2)}

What are the key concerns, questions, and priorities from this perspective?
Provide a brief analysis (2-3 sentences).
"""
            
            response = self.llm_provider.generate(prompt, temperature=0.7)
            return {
                "perspective": perspective,
                "analysis": response,
                "concerns": []  # Could parse from response
            }
        else:
            return {
                "perspective": perspective,
                "analysis": f"Analysis from {perspective} perspective",
                "concerns": ["Needs more detail"]
            }
    
    def _synthesize_perspectives(
        self,
        perspectives: Dict[str, Any]
    ) -> str:
        """Synthesize insights from all perspectives."""
        return "Multiple perspectives considered in evaluation"
