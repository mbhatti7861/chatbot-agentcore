# Bedrock AgentCore Chatbot with Strands Framework & MCP Tools

## Architecture Overview

This project implements a chatbot agent using Amazon Bedrock AgentCore with the Strands agents framework and the **AgentCore Starter Toolkit** for simplified deployment. The agent connects to MCP (Model Context Protocol) tools via AgentCore Gateway, providing read-only access to Confluence and ServiceNow through Lambda function targets.

```
┌─────────────────────────────────────────────────────────────┐
│                        User Request                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         Bedrock AgentCore Runtime (Strands Agent)           │
│              Deployed via Starter Toolkit                    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  agent.py - Main Agent Logic                       │    │
│  │  - Processes conversations                         │    │
│  │  - Routes tool calls to Gateway                    │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              AgentCore Gateway (Lambda Targets)              │
│          Managed via gateway_config.py & Toolkit             │
│                                                              │
│  ┌──────────────────────┐    ┌──────────────────────┐      │
│  │  Confluence MCP      │    │  ServiceNow MCP      │      │
│  │  Lambda Function     │    │  Lambda Function     │      │
│  │  (Read-only)         │    │  (Read-only)         │      │
│  └──────────┬───────────┘    └──────────┬───────────┘      │
└─────────────┼──────────────────────────┼───────────────────┘
              │                          │
              ▼                          ▼
      ┌──────────────┐          ┌──────────────┐
      │  Confluence  │          │  ServiceNow  │
      │    REST API  │          │   REST API   │
      └──────────────┘          └──────────────┘
```

## What is the Bedrock AgentCore Starter Toolkit?

The [Bedrock AgentCore Starter Toolkit](https://github.com/aws/bedrock-agentcore-starter-toolkit) is a CLI tool that simplifies deploying AI agents to Amazon Bedrock AgentCore. It provides:

- **Zero Infrastructure Management**: Automatically deploys your agent to AgentCore Runtime
- **Built-in Gateway Integration**: Easy setup of MCP tools via AgentCore Gateway
- **Simple CLI Commands**: Deploy with a single command
- **Framework Support**: Works with Strands, LangGraph, CrewAI, and other frameworks
- **Memory Integration**: Built-in support for AgentCore Memory
- **Fast Deployment**: From code to production in minutes

## Project Structure

```
bedrock-agentcore-chatbot/
├── OVERVIEW.md                    # This file - complete guide
├── README.md                      # Quick start guide
├── agent.py                       # Main Strands agent implementation
├── gateway_config.py              # Gateway & MCP tool configuration
├── config.yaml                    # Application configuration
├── requirements.txt               # Python dependencies
├── mcp_tools/                     # Lambda-based MCP tool implementations
│   ├── confluence_mcp.py         # Confluence read-only tool
│   └── servicenow_mcp.py         # ServiceNow read-only tool
└── deployment/                    # Deployment scripts and configs
    ├── deploy.sh                 # Deployment script
    └── lambda_deploy.sh          # Lambda function deployment
```

## Components Breakdown

### 1. **agent.py** - Strands Agent Implementation
**Purpose**: Core agent logic using the Strands framework

**Key Features**:
- Integrates with Claude Sonnet 4.5 via Bedrock
- Implements conversation flow and context management
- Declares MCP tools for Gateway integration
- Handles tool invocation and result processing

**Key Code Sections**:
```python
# Agent definition using Strands
agent = Agent(
    model="anthropic.claude-sonnet-4-5-v2:0",
    system_prompt="You are a helpful assistant...",
    tools=[confluence_search, servicenow_search]
)

# Tool definitions for Gateway
@tool
def search_confluence(query: str) -> str:
    """Search Confluence for documentation"""
    # Routes to Gateway Lambda target
    
@tool
def search_servicenow_incidents(query: str) -> str:
    """Search ServiceNow incidents"""
    # Routes to Gateway Lambda target
```

### 2. **gateway_config.py** - AgentCore Gateway Configuration
**Purpose**: Registers Lambda functions as MCP tools in the Gateway

**Key Features**:
- Defines tool schemas for Confluence and ServiceNow
- Maps tools to Lambda function ARNs
- Configures authentication and permissions
- Sets up Gateway routing

**What it does**:
- Creates MCP tool definitions that the agent can discover
- Links each tool to its Lambda implementation
- Handles credential management via Secrets Manager
- Enables the agent to call external APIs safely

### 3. **mcp_tools/** - Lambda-Based MCP Tools
**Purpose**: Lambda functions that implement MCP protocol for external services

#### **confluence_mcp.py**
- **Function**: `search_confluence(query, limit)` - Search Confluence pages
- **Function**: `get_confluence_page(page_id)` - Retrieve full page content
- **API**: Uses Confluence REST API v2
- **Auth**: API token from Secrets Manager (read-only)

#### **servicenow_mcp.py**
- **Function**: `search_incidents(query, priority, state)` - Search incidents
- **Function**: `get_kb_article(article_id)` - Retrieve KB articles
- **API**: Uses ServiceNow Table API
- **Auth**: Basic auth from Secrets Manager (read-only)

### 4. **config.yaml** - Configuration File
**Purpose**: Centralized settings for agent, tools, and AWS resources

**Contains**:
- Agent configuration (model, temperature, etc.)
- Lambda function ARNs for Gateway
- API endpoints for Confluence/ServiceNow
- Secrets Manager secret names
- AWS region settings

### 5. **requirements.txt** - Python Dependencies
**Purpose**: All required Python packages

**Key dependencies**:
- `bedrock-agentcore-starter-toolkit` - CLI for deployment
- `bedrock-agentcore-sdk-python` - Runtime SDK for Strands
- `boto3` - AWS SDK
- `requests` - HTTP client for API calls
- `pyyaml` - Config file parsing

## How It Works - Request Flow

### 1. User Sends Message
User interacts with the agent through the AgentCore Runtime endpoint or your custom interface.

### 2. Agent Processes Request
The Strands agent (agent.py) running in AgentCore Runtime:
- Analyzes the user's message
- Determines if external data is needed
- Decides which tools to invoke (Confluence, ServiceNow, or both)

### 3. Tool Invocation via Gateway
If tools are needed:
- Agent calls the Gateway-registered MCP tools
- Gateway routes the request to the appropriate Lambda function
- Lambda authenticates using Secrets Manager credentials

### 4. Lambda Executes API Call
The Lambda function:
- Retrieves the read-only API credentials
- Makes HTTPS request to Confluence or ServiceNow
- Formats the response in MCP-compatible format
- Returns results to the Gateway

### 5. Gateway Returns Results
Gateway sends the tool results back to the agent in the Runtime.

### 6. Agent Synthesizes Response
The agent:
- Combines tool results with its knowledge
- Generates a natural language response
- Returns the answer to the user

## File-by-File Detailed Explanation

### **agent.py** - Main Agent Implementation
```python
"""
This is the heart of your chatbot. It defines:

1. SYSTEM PROMPT: The agent's personality and behavior
   - "You are a helpful assistant that can search Confluence 
      and ServiceNow..."
   
2. TOOL DECLARATIONS: Functions the agent can call
   @tool
   def search_confluence(query: str) -> str:
       # This registers the tool with the Gateway
       # Agent will automatically call this when it needs
       # to search documentation
       
3. CONVERSATION HANDLER: Main loop that processes messages
   def chat(user_message: str) -> str:
       # Invokes the agent with user input
       # Handles tool calls automatically
       # Returns formatted response

4. STRANDS AGENT SETUP: Configuration
   agent = Agent(
       model="anthropic.claude-sonnet-4-5-v2:0",
       system_prompt=SYSTEM_PROMPT,
       tools=[search_confluence, search_servicenow_incidents]
   )
"""
```

**What happens when you run this**:
1. Agent initializes with Claude Sonnet 4.5
2. Registers Confluence and ServiceNow tools
3. Waits for user input
4. For each message, decides autonomously whether to use tools
5. Returns conversational responses with data from tools

### **gateway_config.py** - Gateway Configuration
```python
"""
This file sets up the AgentCore Gateway as an MCP server.

1. GATEWAY INITIALIZATION:
   - Creates Gateway instance
   - Registers it with your agent
   
2. TOOL REGISTRATION: For each tool, defines:
   - name: "search_confluence"
   - description: When to use this tool
   - input_schema: Parameters (query, limit, etc.)
   - lambda_arn: Which Lambda to invoke
   
3. LAMBDA TARGET MAPPING:
   gateway.register_tool(
       name="search_confluence",
       lambda_arn="arn:aws:lambda:...:function:confluence-mcp",
       description="Search internal documentation"
   )
   
4. AUTHENTICATION SETUP:
   - Configures Secrets Manager integration
   - Sets IAM permissions for Lambda invocation
"""
```

**Why this is needed**:
- Bridges your agent and Lambda functions
- Provides tool discovery for the agent
- Manages secure credential passing
- Handles routing and error handling

### **mcp_tools/confluence_mcp.py** - Confluence Lambda
```python
"""
Lambda function that implements Confluence MCP tool.

STRUCTURE:
1. lambda_handler(event, context):
   - Entry point for Lambda invocation
   - Receives tool invocation from Gateway
   
2. ConfluenceTool class:
   - __init__: Gets credentials from Secrets Manager
   - search_confluence(): Calls Confluence API
   - get_confluence_page(): Retrieves page content
   - Helper methods for formatting

API CALLS:
- Endpoint: /rest/api/content/search
- Auth: Bearer token (API token)
- Permissions: Read-only (no create/update/delete)

RESPONSE FORMAT (MCP):
{
    "success": true,
    "results": [
        {
            "id": "123456",
            "title": "AWS Best Practices",
            "space": "Engineering",
            "url": "https://...",
            "excerpt": "..."
        }
    ]
}
"""
```

**Security Considerations**:
- Uses read-only API token
- Token stored in Secrets Manager (encrypted)
- Lambda has minimal IAM permissions
- No write operations possible

### **mcp_tools/servicenow_mcp.py** - ServiceNow Lambda
```python
"""
Lambda function that implements ServiceNow MCP tool.

STRUCTURE:
1. lambda_handler(event, context):
   - Entry point for Lambda invocation
   
2. ServiceNowTool class:
   - search_incidents(): Queries incident table
   - get_kb_article(): Retrieves KB articles
   - Priority/state filtering
   
API CALLS:
- Endpoint: /api/now/table/incident
- Auth: Basic authentication
- Query: sysparm_query for filtering
- Fields: Only necessary fields returned

FEATURES:
- Search incidents by keyword
- Filter by priority (Critical, High, Medium, Low)
- Filter by state (New, In Progress, Resolved)
- Retrieve KB articles by ID
"""
```

**Read-Only Enforcement**:
- Uses ServiceNow account with read-only role
- No POST/PUT/DELETE methods implemented
- Only GET requests to table APIs

### **config.yaml** - Configuration
```yaml
# AGENT CONFIGURATION
agent:
  model_id: "anthropic.claude-sonnet-4-5-v2:0"
  temperature: 0.7          # Creativity level
  max_tokens: 4096          # Max response length
  
# GATEWAY CONFIGURATION
gateway:
  confluence_lambda: "arn:aws:lambda:..."
  servicenow_lambda: "arn:aws:lambda:..."
  
# API ENDPOINTS
confluence:
  base_url: "https://yourcompany.atlassian.net"
  secret_name: "bedrock-agent/confluence-creds"
  
servicenow:
  base_url: "https://yourinstance.service-now.com"
  secret_name: "bedrock-agent/servicenow-creds"
```

**How to customize**:
- Change model to different Claude versions
- Adjust temperature for more/less creativity
- Update endpoints for your instances
- Modify secret names as needed

## Setup and Deployment Guide

### Prerequisites

1. **AWS Account** with access to:
   - Amazon Bedrock (AgentCore enabled)
   - AWS Lambda
   - AWS Secrets Manager
   - IAM (for role creation)

2. **API Access**:
   - Confluence API token (read-only)
   - ServiceNow credentials (read-only role)

3. **Local Environment**:
   - Python 3.11 or later
   - AWS CLI configured with credentials
   - `uv` or `pip` for package installation

### Step 1: Install the Starter Toolkit

```bash
# Install uv (recommended)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install the starter toolkit
uv pip install bedrock-agentcore-starter-toolkit
# OR
pip install bedrock-agentcore-starter-toolkit
```

### Step 2: Clone This Repository

```bash
git clone <your-repo-url>
cd bedrock-agentcore-chatbot
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Secrets

Create secrets in AWS Secrets Manager for API credentials:

```bash
# Confluence credentials
aws secretsmanager create-secret \
    --name bedrock-agent/confluence-credentials \
    --secret-string '{
        "api_token": "your-confluence-api-token",
        "email": "your-email@company.com"
    }'

# ServiceNow credentials
aws secretsmanager create-secret \
    --name bedrock-agent/servicenow-credentials \
    --secret-string '{
        "username": "your-servicenow-username",
        "password": "your-servicenow-password"
    }'
```

### Step 5: Deploy Lambda Functions

Deploy the MCP tool Lambda functions:

```bash
# Deploy Confluence Lambda
cd mcp_tools
zip -r confluence_mcp.zip confluence_mcp.py
aws lambda create-function \
    --function-name confluence-mcp-tool \
    --runtime python3.11 \
    --handler confluence_mcp.lambda_handler \
    --zip-file fileb://confluence_mcp.zip \
    --role <lambda-execution-role-arn> \
    --environment Variables="{
        CONFLUENCE_BASE_URL=https://yourcompany.atlassian.net,
        CONFLUENCE_SECRET_NAME=bedrock-agent/confluence-credentials
    }"

# Deploy ServiceNow Lambda
zip -r servicenow_mcp.zip servicenow_mcp.py
aws lambda create-function \
    --function-name servicenow-mcp-tool \
    --runtime python3.11 \
    --handler servicenow_mcp.lambda_handler \
    --zip-file fileb://servicenow_mcp.zip \
    --role <lambda-execution-role-arn> \
    --environment Variables="{
        SERVICENOW_BASE_URL=https://yourinstance.service-now.com,
        SERVICENOW_SECRET_NAME=bedrock-agent/servicenow-credentials
    }"
```

### Step 6: Update config.yaml

Update the Lambda ARNs in `config.yaml` with the ARNs from Step 5:

```yaml
mcp_tools:
  confluence_lambda_arn: "arn:aws:lambda:us-east-1:123456789:function:confluence-mcp-tool"
  servicenow_lambda_arn: "arn:aws:lambda:us-east-1:123456789:function:servicenow-mcp-tool"
```

### Step 7: Configure the Gateway

Run the gateway configuration script to register MCP tools:

```bash
python gateway_config.py
```

This will:
- Create the AgentCore Gateway
- Register Confluence and ServiceNow tools
- Map tools to Lambda functions
- Set up authentication

### Step 8: Deploy the Agent with Starter Toolkit

Use the Starter Toolkit CLI to deploy your agent:

```bash
# Deploy to AgentCore Runtime
agentcore deploy \
    --agent-file agent.py \
    --name confluence-servicenow-chatbot \
    --runtime python3.11 \
    --memory 512 \
    --timeout 300
```

This command:
- Packages your agent code
- Creates AgentCore Runtime environment
- Deploys the agent serverlessly
- Returns an endpoint URL for invocation

### Step 9: Test the Agent

```bash
# Test locally first
python agent.py

# Or invoke the deployed agent
agentcore invoke \
    --agent-name confluence-servicenow-chatbot \
    --message "Search Confluence for AWS deployment guides"
```

## Example Usage

### Example 1: Search Confluence
```
User: "Find documentation about deploying to production"

Agent: Let me search our Confluence for deployment documentation.
       [Calls search_confluence tool via Gateway]
       
       I found several relevant pages:
       
       1. "Production Deployment Guide" in Engineering space
          - Covers deployment process, rollback procedures
          - Link: https://confluence.../deploy-guide
       
       2. "AWS Production Checklist" in DevOps space
          - Pre-deployment checklist
          - Link: https://confluence.../aws-checklist
       
       Would you like me to get more details from any of these pages?
```

### Example 2: Search ServiceNow
```
User: "Show me recent P1 incidents"

Agent: Let me check ServiceNow for Priority 1 incidents.
       [Calls search_servicenow_incidents tool via Gateway]
       
       Here are the recent P1 incidents:
       
       1. INC0012345 - Database connection timeout
          Status: In Progress
          Opened: 2 hours ago
          Assigned to: John Smith
       
       2. INC0012340 - API authentication failures
          Status: Resolved
          Opened: Yesterday
          
       Would you like more details on any of these incidents?
```

### Example 3: Multi-Tool Query
```
User: "Are there any Confluence docs about the authentication issue 
       in incident INC0012340?"

Agent: Let me check both ServiceNow and Confluence for you.
       [Calls search_servicenow_incidents AND search_confluence]
       
       From ServiceNow incident INC0012340:
       - Issue: API authentication failures with OAuth
       - Resolution: Updated token refresh logic
       
       From Confluence:
       - Found "OAuth Implementation Guide" which documents the
         authentication flow and token refresh process
         Link: https://confluence.../oauth-guide
       
       The incident resolution aligns with the documented OAuth
       refresh process in our Confluence guide.
```

## Customization and Extension

### Adding More MCP Tools

1. **Create new Lambda function** in `mcp_tools/`:
```python
# mcp_tools/jira_mcp.py
def search_jira_issues(query: str) -> dict:
    # Implementation
    pass
```

2. **Register in gateway_config.py**:
```python
def _jira_search_tool(self) -> Dict[str, Any]:
    return {
        "name": "search_jira",
        "description": "Search Jira for issues",
        # ... schema ...
    }
```

3. **Update agent.py** with new tool:
```python
@tool
def search_jira(query: str) -> str:
    """Search Jira issues"""
    pass

# Add to agent tools list
agent = Agent(
    tools=[search_confluence, search_servicenow, search_jira]
)
```

### Modifying Agent Behavior

**Change personality** (agent.py):
```python
SYSTEM_PROMPT = """
You are a technical support assistant specializing in 
infrastructure issues. You are concise and direct.
Always provide ticket numbers and links.
"""
```

**Adjust model parameters** (config.yaml):
```yaml
agent:
  temperature: 0.3  # Lower = more focused
  max_tokens: 2048  # Shorter responses
  top_p: 0.95       # Nucleus sampling
```

### Enabling Write Operations ([WARNING] Use with Caution)

To enable write operations (e.g., create Confluence page, update ServiceNow incident):

1. **Update Lambda IAM role** with write permissions
2. **Implement write methods** in MCP tools:
```python
def create_confluence_page(title: str, content: str) -> dict:
    # Use POST to Confluence API
    pass
```
3. **Add approval workflow** in agent logic:
```python
# Require confirmation before writes
if action_type == "write":
    confirm = get_user_confirmation()
    if not confirm:
        return "Action cancelled"
```
4. **Enable audit logging** in CloudWatch

## Security Best Practices

### Read-Only Access
- [OK] Use read-only API tokens/credentials
- [OK] Create dedicated service accounts with minimal permissions
- [OK] Regular credential rotation via Secrets Manager

### Network Security
- [OK] Lambda functions in private subnets (optional but recommended)
- [OK] VPC endpoints for Bedrock access
- [OK] Security groups restricting outbound traffic
- [OK] All API calls over HTTPS/TLS

### IAM Permissions (Least Privilege)
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue"
      ],
      "Resource": "arn:aws:secretsmanager:*:*:secret:bedrock-agent/*"
    }
  ]
}
```

### Monitoring and Logging
- [OK] CloudWatch Logs for Lambda execution
- [OK] AgentCore Observability for tracing
- [OK] AWS CloudTrail for API audit logs
- [OK] Alerts on unusual activity patterns

## Cost Estimation

### Monthly Costs (Moderate Usage)

**Bedrock AgentCore Runtime**:
- Agent invocations: ~1,000 per month
- Cost: $0.00004 per invocation = **$0.04**

**Bedrock Model (Claude Sonnet 4.5)**:
- Input tokens: ~500K tokens/month
- Output tokens: ~250K tokens/month
- Cost: (500K × $0.003) + (250K × $0.015) = **$5.25**

**Lambda Functions**:
- Invocations: ~2,000 per month
- Duration: 500ms average, 512MB memory
- Cost: Within free tier or **~$0.50**

**Secrets Manager**:
- 2 secrets × $0.40 = **$0.80**

**AgentCore Gateway**:
- Tool invocations: ~2,000 per month
- Cost: $0.0001 per invocation = **$0.20**

**Total Estimated Cost**: **$6-7/month** for moderate usage

### Cost Optimization Tips
- Use caching for frequently accessed data
- Implement request throttling
- Set appropriate timeout values
- Use Reserved Capacity for high-volume usage

## Troubleshooting

### Common Issues

**Issue: "Agent not found" or deployment fails**
- Solution: Ensure AWS credentials are configured correctly
- Check: `aws sts get-caller-identity`
- Verify: Bedrock AgentCore is enabled in your region

**Issue: "Tool invocation failed"**
- Check CloudWatch Logs for Lambda function errors
- Verify Lambda has correct environment variables
- Confirm Secrets Manager secrets exist and are readable

**Issue: "Authentication failed" for Confluence/ServiceNow**
- Verify API credentials in Secrets Manager
- Test credentials directly with API:
  ```bash
  curl -H "Authorization: Bearer YOUR_TOKEN" \
       https://yourinstance.atlassian.net/rest/api/content
  ```
- Check API token has read permissions

**Issue: "Gateway timeout"**
- Increase Lambda timeout in config
- Check network connectivity (VPC/security groups)
- Verify API endpoints are accessible

**Issue: Empty responses from tools**
- Check Lambda CloudWatch Logs for errors
- Verify API query syntax
- Test with simplified queries

### Debugging Tips

**Enable debug mode** (config.yaml):
```yaml
agent:
  debug: true
```

**View Lambda logs**:
```bash
aws logs tail /aws/lambda/confluence-mcp-tool --follow
```

**Test Lambda directly**:
```bash
aws lambda invoke \
    --function-name confluence-mcp-tool \
    --payload '{"action":"search_confluence","parameters":{"query":"AWS"}}' \
    response.json
cat response.json
```

**Trace agent execution**:
```python
# In agent.py
response = agent.chat(
    message,
    enable_trace=True  # Shows tool calls in output
)
```

## Next Steps and Enhancements

### MVP Enhancements
1. **Add conversation memory** across sessions
2. **Implement caching** for frequently accessed docs
3. **Create web UI** using Streamlit or Gradio
4. **Add user authentication** with AgentCore Identity
5. **Enable multi-turn conversations** with context

### Production Readiness
1. **Set up CI/CD pipeline** for automated deployments
2. **Add comprehensive error handling** and retries
3. **Implement monitoring** with CloudWatch alarms
4. **Create runbooks** for operational procedures
5. **Add rate limiting** and throttling
6. **Set up automated testing** for tools

### Advanced Features
1. **Multi-modal support**: Add document upload/analysis
2. **Voice interface**: Integrate with Amazon Transcribe/Polly
3. **Slack/Teams integration**: Deploy as a bot
4. **Approval workflows**: For write operations
5. **Custom knowledge bases**: Use AgentCore Memory for domain knowledge

## Additional Resources

- **AWS Documentation**: [Bedrock AgentCore Docs](https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html)
- **Starter Toolkit GitHub**: [aws/bedrock-agentcore-starter-toolkit](https://github.com/aws/bedrock-agentcore-starter-toolkit)
- **Strands Framework**: [Strands Agents Documentation](https://github.com/anthropics/anthropic-sdk-python)
- **MCP Protocol**: [Model Context Protocol Spec](https://spec.modelcontextprotocol.io/)
- **Confluence API**: [Confluence REST API v2](https://developer.atlassian.com/cloud/confluence/rest/v2/)
- **ServiceNow API**: [ServiceNow REST API](https://developer.servicenow.com/dev.do#!/reference/api/latest/rest)
- **Discord Community**: [AgentCore Preview Discord](https://discord.gg/bedrockagentcore-preview)

## Support and Contributions

- **Issues**: Report issues in this repository
- **Questions**: Ask in the Discord community
- **Contributions**: PRs welcome! See CONTRIBUTING.md

---

For questions or issues, please open a GitHub issue or reach out in the Discord community.