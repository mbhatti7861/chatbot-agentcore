"""
Bedrock AgentCore Chatbot - Main Agent

This agent uses the Strands framework and connects to Confluence and ServiceNow
via AgentCore Gateway with Lambda-based MCP tools.

Deploy with: agentcore deploy --agent-file agent.py --name confluence-servicenow-bot
"""

from strands import Agent, tool
import yaml
import os

# Load configuration
with open('config.yaml', 'r') as f:
    CONFIG = yaml.safe_load(f)

# System prompt for the agent
SYSTEM_PROMPT = """You are a helpful AI assistant that can search internal company documentation 
and support systems. You have access to:

1. Confluence - Internal wiki and documentation
2. ServiceNow - Incident management and knowledge base

When users ask questions:
- Use search_confluence for documentation, guides, policies, and wiki pages
- Use search_servicenow_incidents for support tickets, outages, and issues
- Use get_servicenow_kb_article for troubleshooting guides

Always provide relevant links so users can read more details. Be concise but helpful.
"""


# MCP Tool Definitions - These route to Lambda functions via Gateway

@tool
def search_confluence(query: str, limit: int = 5) -> dict:
    """
    Search Confluence for internal documentation and wiki pages.
    
    Use this when users ask about:
    - Internal documentation
    - Company policies
    - How-to guides
    - Team wiki pages
    - Technical documentation
    
    Args:
        query: Search keywords to find relevant pages
        limit: Maximum number of results to return (default: 5)
    
    Returns:
        Dictionary with search results including titles, links, and excerpts
    """
    # This function signature registers the tool with AgentCore Gateway
    # The actual implementation is in the Lambda function
    # Gateway will route this call to: confluence-mcp-tool Lambda
    pass


@tool
def get_confluence_page(page_id: str) -> dict:
    """
    Retrieve the full content of a specific Confluence page.
    
    Use this after searching to get detailed page content.
    
    Args:
        page_id: The Confluence page ID from search results
    
    Returns:
        Dictionary with page title, content, and metadata
    """
    # Routes to confluence-mcp-tool Lambda
    pass


@tool
def search_servicenow_incidents(
    query: str,
    priority: str = None,
    state: str = None,
    limit: int = 10
) -> dict:
    """
    Search ServiceNow for incidents and support tickets.
    
    Use this when users ask about:
    - Current incidents
    - System outages
    - Support tickets
    - Known issues
    
    Args:
        query: Search keywords to find incidents
        priority: Filter by priority (1=Critical, 2=High, 3=Medium, 4=Low)
        state: Filter by state (New, In Progress, Resolved, Closed)
        limit: Maximum number of results (default: 10)
    
    Returns:
        Dictionary with incident details including number, description, status
    """
    # Routes to servicenow-mcp-tool Lambda
    pass


@tool
def get_servicenow_kb_article(article_id: str) -> dict:
    """
    Retrieve a ServiceNow knowledge base article for troubleshooting.
    
    Use this to get detailed troubleshooting guides and documentation.
    
    Args:
        article_id: The KB article ID (e.g., KB0010001)
    
    Returns:
        Dictionary with article title, content, and metadata
    """
    # Routes to servicenow-mcp-tool Lambda
    pass

# Agent Configuration

# Initialize the Strands agent
agent = Agent(
    # Model configuration
    model=CONFIG['agent']['model_id'],
    temperature=CONFIG['agent'].get('temperature', 0.7),
    max_tokens=CONFIG['agent'].get('max_tokens', 4096),
    
    # Agent behavior
    system_prompt=SYSTEM_PROMPT,
    
    # Available tools - these will be registered with Gateway
    tools=[
        search_confluence,
        get_confluence_page,
        search_servicenow_incidents,
        get_servicenow_kb_article
    ],
    
    # Optional: Enable streaming responses
    stream=True
)

# Interactive Chat Interface (for local testing)

def main():
    """
    Run an interactive chat session with the agent.
    
    For local testing: python agent.py
    For deployment: agentcore deploy --agent-file agent.py
    """
    print("=" * 70)
    print("Bedrock AgentCore Chatbot")
    print("Connected to: Confluence & ServiceNow via AgentCore Gateway")
    print("Model: Claude Sonnet 4.5")
    print("=" * 70)
    print("\nCommands:")
    print("  Type your question and press Enter")
    print("  'quit' or 'exit' to end the session")
    print("  'clear' to reset conversation history")
    print()
    
    conversation_history = []
    
    while True:
        # Get user input
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        
        if not user_input:
            continue
        
        # Handle commands
        if user_input.lower() in ['quit', 'exit']:
            print("Goodbye!")
            break
        
        if user_input.lower() == 'clear':
            conversation_history = []
            print("Conversation history cleared")
            continue
        
        # Add user message to history
        conversation_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Get agent response
        print("\nAgent: ", end="", flush=True)
        
        try:
            # Invoke the agent with conversation history
            response = agent.chat(
                messages=conversation_history,
                enable_trace=CONFIG['agent'].get('debug', False)
            )
            
            # Print the response
            print(response)
            
            # Add agent response to history
            conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            # Show tool usage in debug mode
            if CONFIG['agent'].get('debug', False) and hasattr(response, 'tool_calls'):
                if response.tool_calls:
                    print("\nTools used:", [tc.name for tc in response.tool_calls])
        
        except Exception as e:
            print(f"\nError: {str(e)}")
            # Remove last user message if there was an error
            conversation_history.pop()

# AgentCore Runtime Entry Point

def lambda_handler(event, context):
    """
    AWS Lambda handler for AgentCore Runtime.
    
    This is automatically called when the agent is deployed to AgentCore Runtime
    via the starter toolkit.
    
    Args:
        event: Contains the user message and session information
        context: Lambda context
    
    Returns:
        Agent response
    """
    # Extract user message from event
    user_message = event.get('message', '')
    session_id = event.get('session_id', 'default')
    
    # Get conversation history if available
    conversation_history = event.get('history', [])
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    try:
        # Invoke the agent
        response = agent.chat(
            messages=conversation_history,
            enable_trace=event.get('enable_trace', False)
        )
        
        return {
            'statusCode': 200,
            'body': {
                'response': response,
                'session_id': session_id
            }
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'body': {
                'error': str(e)
            }
        }


if __name__ == "__main__":
    # Run interactive chat when executed directly
    main()