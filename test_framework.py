"""
Simple test to verify the agentic framework works.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        from jira_evaluator.agents.agent_base import Agent, AgentContext, AgentMessage
        print("[OK] Agent base classes imported")
        
        from jira_evaluator.agents.orchestrator import AgentOrchestrator
        print("[OK] Orchestrator imported")
        
        from jira_evaluator.agents.business_context_agent import BusinessContextAgent
        from jira_evaluator.agents.acceptance_criteria_agent import AcceptanceCriteriaAgent
        from jira_evaluator.agents.invest_validator_agent import INVESTValidatorAgent
        from jira_evaluator.agents.recommendation_agent import RecommendationAgent
        from jira_evaluator.agents.quality_scorer_agent import QualityScorerAgent
        print("[OK] All specialized agents imported")
        
        from jira_evaluator.core.tools import Tool, ToolRegistry
        from jira_evaluator.core.memory import ShortTermMemory, LongTermMemory
        from jira_evaluator.core.reasoning import ChainOfThought, SelfReflection
        print("[OK] Core framework components imported")
        
        from jira_evaluator.config import DEFAULT_CONFIG, VERBOSE_CONFIG, MINIMAL_CONFIG
        print("[OK] Configuration imported")
        
        from jira_evaluator.models import AgentEvaluationResult
        print("[OK] Extended models imported")
        
        return True
    except Exception as e:
        print(f"[FAIL] Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_orchestrator_creation():
    """Test creating an orchestrator without LLM."""
    print("\nTesting orchestrator creation...")
    
    try:
        from jira_evaluator.agents.orchestrator import AgentOrchestrator
        
        orchestrator = AgentOrchestrator(
            llm_provider=None,
            enable_memory=False,
            verbose=False
        )
        
        agents = orchestrator.list_agents()
        print(f"[OK] Orchestrator created with {len(agents)} agents")
        print(f"  Agents: {', '.join(agents)}")
        
        return True
    except Exception as e:
        print(f"[FAIL] Orchestrator creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_context():
    """Test agent context creation."""
    print("\nTesting agent context...")
    
    try:
        from jira_evaluator.agents.agent_base import AgentContext, AgentMessage
        
        context = AgentContext(
            backlog_item={"title": "Test", "description": "Test item"}
        )
        
        message = AgentMessage(
            sender="test_agent",
            receiver="other_agent",
            content="Test message"
        )
        
        context.add_message(message)
        context.set_state("test_key", "test_value")
        
        value = context.get_state("test_key")
        messages = context.get_messages_for("other_agent")
        
        print(f"[OK] Context created with {len(context.messages)} messages")
        print(f"[OK] State management working: {value}")
        
        return True
    except Exception as e:
        print(f"[FAIL] Context test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_tools():
    """Test tool system."""
    print("\nTesting tool system...")
    
    try:
        from jira_evaluator.core.tools import ToolRegistry, TextAnalysisTool
        
        registry = ToolRegistry()
        tools = registry.list_tools()
        
        print(f"[OK] Tool registry created with {len(tools)} tools")
        print(f"  Tools: {', '.join(tools)}")
        
        # Test text analysis tool
        text_tool = registry.get_tool("analyze_text")
        result = text_tool.execute(
            text="This is a test of the text analysis tool with some content.",
            criteria=["length", "clarity"]
        )
        
        print(f"[OK] Text analysis tool executed")
        print(f"  Word count: {result.get('word_count')}")
        print(f"  Scores: {result.get('scores')}")
        
        return True
    except Exception as e:
        print(f"[FAIL] Tool test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_memory():
    """Test memory systems."""
    print("\nTesting memory systems...")
    
    try:
        from jira_evaluator.core.memory import ShortTermMemory, LongTermMemory
        
        # Test short-term memory
        stm = ShortTermMemory(capacity=10)
        stm.add("test1", {"data": "value1"}, importance=0.8)
        stm.add("test2", {"data": "value2"}, importance=0.6)
        
        entry = stm.get("test1")
        recent = stm.get_recent(limit=2)
        
        print(f"[OK] Short-term memory working: {stm.size()} entries")
        print(f"  Retrieved entry: {entry.id if entry else 'None'}")
        print(f"  Recent entries: {len(recent)}")
        
        # Test long-term memory
        ltm = LongTermMemory()
        ltm.add_pattern({"category": "test", "pattern": "test_pattern"})
        patterns = ltm.get_patterns()
        
        print(f"[OK] Long-term memory working: {len(patterns)} patterns")
        
        return True
    except Exception as e:
        print(f"[FAIL] Memory test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("AGENTIC FRAMEWORK VERIFICATION TESTS")
    print("=" * 60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Orchestrator Creation", test_orchestrator_creation()))
    results.append(("Agent Context", test_agent_context()))
    results.append(("Tool System", test_tools()))
    results.append(("Memory Systems", test_memory()))
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "PASS" if passed else "FAIL"
        symbol = "[+]" if passed else "[-]"
        print(f"{symbol} {test_name}: {status}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\nSUCCESS: All tests passed! The agentic framework is working correctly.")
        return 0
    else:
        print(f"\nWARNING: {total - passed} test(s) failed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
