# Bedrock AgentCore Chatbot

A production-ready chatbot agent built with Amazon Bedrock AgentCore, using the Strands framework and MCP tools for Confluence and ServiceNow integration.

## Quick Start

### Prerequisites

- AWS Account with Bedrock AgentCore access
- Python 3.11+
- Confluence instance with API access
- ServiceNow instance with API access
- AWS CLI configured

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd bedrock-agentcore-chatbot

# Install the starter toolkit
pip install bedrock-agentcore-starter-toolkit

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. **Set up API credentials in AWS Secrets Manager**:

```bash
# Confluence credentials
aws secretsmanager create-secret \
    --name bedrock-agent/confluence-credentials \
    --secret-string '{"api_token":"YOUR_TOKEN","email":"your@email.com"}'

# ServiceNow credentials
aws secretsmanager create-secret \
    --name bedrock-agent/servicenow-credentials \
    --secret-string '{"username":"YOUR_USER","password":"YOUR_PASS"}'
```

2. **Update config.yaml**:
   - Set your Confluence and ServiceNow URLs
   - Update AWS region if needed

3. **Deploy Lambda functions** (see deployment section below)

4. **Update config.yaml** with Lambda ARNs

### Deployment

#### Step 1: Deploy MCP Tool Lambdas

```bash
cd mcp_tools

# Package and deploy Confluence Lambda
zip confluence_mcp.zip confluence_mcp.py
aws lambda create-function \
    --function-name confluence-mcp-tool \
    --runtime python3.11 \
    --handler confluence_mcp.lambda_handler \
    --zip-file fileb://confluence_mcp.zip \
    --role <YOUR_LAMBDA_ROLE_ARN> \
    --environment Variables="{CONFLUENCE_BASE_URL=https://your-instance.atlassian.net,CONFLUENCE_SECRET_NAME=bedrock-agent/confluence-credentials}"

# Package and deploy ServiceNow Lambda
zip servicenow_mcp.zip servicenow_mcp.py
aws lambda create-function \
    --function-name servicenow-mcp-tool \
    --runtime python3.11 \
    --handler servicenow_mcp.lambda_handler \
    --zip-file fileb://servicenow_mcp.zip \
    --role <YOUR_LAMBDA_ROLE_ARN> \
    --environment Variables="{SERVICENOW_BASE_URL=https://your-instance.service-now.com,SERVICENOW_SECRET_NAME=bedrock-agent/servicenow-credentials}"
```

#### Step 2: Configure Gateway

```bash
# Register MCP tools with AgentCore Gateway
python gateway_config.py
```

#### Step 3: Deploy Agent

```bash
# Deploy agent to AgentCore Runtime
agentcore deploy \
    --agent-file agent.py \
    --name confluence-servicenow-chatbot \
    --runtime python3.11 \
    --memory 512 \
    --timeout 300
```

### Testing

```bash
# Test locally
python agent.py

# Test deployed agent
agentcore invoke \
    --agent-name confluence-servicenow-chatbot \
    --message "Search Confluence for deployment guides"
```

## Architecture

```
User ──> AgentCore Runtime (Strands Agent)
              │
              ├──> AgentCore Gateway
              │         ├──> Confluence Lambda (MCP Tool)
              │         └──> ServiceNow Lambda (MCP Tool)
              │
              └──> Claude Sonnet 4.5 (via Bedrock)
```

## Features

- **Confluence Search**: Query internal documentation and wiki pages
- **ServiceNow Integration**: Search incidents and KB articles
- **Read-Only Access**: Secure, minimal permissions
- **Serverless**: Zero infrastructure management with AgentCore Runtime
- **MCP Protocol**: Standardized tool integration via Gateway
- **Lambda Targets**: Scalable, isolated tool execution

## Project Structure

```
bedrock-agentcore-chatbot/
├── OVERVIEW.md              # Detailed documentation
├── README.md                # This file
├── agent.py                 # Main Strands agent
├── gateway_config.py        # Gateway setup script
├── config.yaml              # Configuration
├── requirements.txt         # Python dependencies
└── mcp_tools/              # Lambda MCP tools
    ├── confluence_mcp.py   # Confluence tool
    └── servicenow_mcp.py   # ServiceNow tool
```

## Example Queries

**Confluence Search**:
```
"Find documentation about AWS deployment best practices"
"Search for onboarding guides in Confluence"
```

**ServiceNow Search**:
```
"Show me recent P1 incidents"
"Find incidents related to authentication issues"
```

**Multi-Tool**:
```
"Are there any Confluence docs about incident INC0012345?"
```

## Security

- Read-only API credentials
- Secrets in AWS Secrets Manager
- Least-privilege IAM roles
- HTTPS/TLS for all API calls
- No credentials in code

## Cost Estimate

For moderate usage (~1000 requests/month):
- Bedrock AgentCore: ~$0.04
- Claude Sonnet 4.5: ~$5-10
- Lambda: <$1 (free tier)
- Total: **$6-12/month**

## Customization

See [OVERVIEW.md](OVERVIEW.md) for detailed information on:
- Adding more MCP tools
- Modifying agent behavior
- Enabling write operations
- Production deployment

## Documentation

- [Complete Overview](OVERVIEW.md) - Detailed architecture and setup guide
- [Bedrock AgentCore Docs](https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html)
- [Starter Toolkit](https://github.com/aws/bedrock-agentcore-starter-toolkit)
- [MCP Protocol](https://spec.modelcontextprotocol.io/)
