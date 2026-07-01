import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from agents.orchestrator import Orchestrator
from tests.test_validators import validate_latex_balance, validate_mermaid_syntax
from providers.gemini import GeminiProvider

@pytest.mark.asyncio
async def test_intent_classification():
    """
    Verifies that the orchestrator classifies intents correctly based on model JSON output.
    """
    orchestrator = Orchestrator()
    
    mock_provider = MagicMock()
    mock_provider.chat = AsyncMock(return_value='{"intent": "learn_concept", "subject": "Math", "topic": "Fractions"}')
    
    with patch("agents.orchestrator.get_provider", return_value=mock_provider):
        intent_data = await orchestrator.classify_intent(
            message="Explain fractions",
            grade="Class 4",
            board="CBSE",
            subjects=["Math"],
            history=[]
        )
        assert intent_data["intent"] == "learn_concept"
        assert intent_data["subject"] == "Math"
        assert intent_data["topic"] == "Fractions"

@pytest.mark.asyncio
async def test_academic_chat():
    """
    Mocks provider streaming for an academic prompt and verifies that the output
    passes LaTeX and Mermaid syntax validators.
    """
    orchestrator = Orchestrator()
    
    mock_provider = MagicMock()
    # Mock classification to intent: chat
    mock_provider.chat = AsyncMock(return_value='{"intent": "chat", "subject": "Math"}')
    
    # Mock the streamed tokens
    async def mock_stream_chat(*args, **kwargs):
        tokens = [
            "Here is an explanation of fractions.\n",
            "Let's write a fraction: $\\frac{1}{2}$.\n",
            "And a simple flowchart:\n",
            "```mermaid\n",
            "graph TD\n",
            '    A["Numerator (Top)"] --> B["Denominator (Bottom)"]\n',
            "```\n",
            "Hope this helps!"
        ]
        for token in tokens:
            yield token
            
    mock_provider.stream_chat = mock_stream_chat
    
    with patch("agents.orchestrator.get_provider", return_value=mock_provider):
        tokens = []
        async for token in orchestrator.stream(
            message="Explain numerator and denominator",
            history=[],
            grade="Class 4",
            board="CBSE",
            subjects=["Math"],
            subject_override="Math",
            mode="chat"
        ):
            if not token.startswith("\n__META__"):
                tokens.append(token)
                
        full_response = "".join(tokens).strip()
        
        # Verify static validators pass on the simulated output
        assert validate_latex_balance(full_response) is True
        assert validate_mermaid_syntax(full_response) is True

@pytest.mark.asyncio
async def test_off_topic_chat():
    """
    Mocks provider streaming for off-topic query and verifies redirection behavior.
    """
    orchestrator = Orchestrator()
    
    mock_provider = MagicMock()
    mock_provider.chat = AsyncMock(return_value='{"intent": "chat", "subject": "Physics"}')
    
    async def mock_stream_chat(*args, **kwargs):
        # Return educational redirection
        yield "I'm sorry, I don't have access to real-time information or this topic is outside our educational scope. Let's focus on your study subjects like Math and Science!"
        
    mock_provider.stream_chat = mock_stream_chat
    
    with patch("agents.orchestrator.get_provider", return_value=mock_provider):
        tokens = []
        async for token in orchestrator.stream(
            message="who won in football finals",
            history=[],
            grade="Class 10",
            board="CBSE",
            subjects=["Physics"],
            subject_override="Physics",
            mode="chat"
        ):
            if not token.startswith("\n__META__"):
                tokens.append(token)
                
        full_response = "".join(tokens).strip()
        assert "ValueError" not in full_response
        assert "quick accessor" not in full_response
        
        lower_resp = full_response.lower()
        has_study_keywords = any(k in lower_resp for k in ["tutor", "math", "science", "physics", "chemistry", "biology", "studies", "educational", "subject"])
        assert has_study_keywords is True

@pytest.mark.asyncio
async def test_provider_exception_handling():
    """
    Tests that the GeminiProvider handles API exceptions (like ResourceExhausted 429)
    gracefully by returning the fallback message instead of raising/crashing.
    """
    # Create the provider
    with patch("providers.gemini.genai.configure"):
        provider = GeminiProvider()
        
    # Mock loop.run_in_executor to raise a ResourceExhausted exception
    with patch("asyncio.get_event_loop") as mock_loop_getter:
        mock_loop = MagicMock()
        mock_loop_getter.return_value = mock_loop
        
        # Make run_in_executor raise exception
        mock_loop.run_in_executor = AsyncMock(side_effect=Exception("ResourceExhausted: 429"))
        
        # Test blocking chat
        res = await provider.chat(
            messages=[{"role": "user", "content": "Hello"}],
            system_prompt="Test prompt"
        )
        assert "outside our educational scope" in res
        
        # Test streaming chat
        generator = provider.stream_chat(
            messages=[{"role": "user", "content": "Hello"}],
            system_prompt="Test prompt"
        )
        streamed_tokens = []
        async for token in generator:
            streamed_tokens.append(token)
            
        full_stream_res = "".join(streamed_tokens)
        assert "outside our educational scope" in full_stream_res
