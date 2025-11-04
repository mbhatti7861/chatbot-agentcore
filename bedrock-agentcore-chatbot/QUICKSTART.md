# Quick Reference Guide

## Project Structure

```
bedrock-agentcore-chatbot/
├── OVERVIEW.md                      # Complete detailed guide (READ THIS!)
├── README.md                        # Quick start guide
├── agent.py                         # Main Strands agent implementation
├── gateway_config.py                # Gateway & tool registration
├── config.yaml                      # Configuration file
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Git ignore rules
├── LICENSE                          # Apache 2.0 license
├── deployment/                      # Deployment scripts
│   ├── setup_secrets.sh            # Create Secrets Manager secrets
│   └── deploy_lambda.sh            # Deploy Lambda functions
└── mcp_tools/                       # Lambda MCP tool implementations
    ├── confluence_mcp.py           # Confluence read-only tool
    └── servicenow_mcp.py           # ServiceNow read-only tool
```

## 5-Minute Setup

### 1. Install Toolkit
```bash
pip install bedrock-agentcore-starter-toolkit
pip install -r requirements.txt
```

### 2. Setup Credentials
```bash
./deployment/setup_secrets.sh
```

### 3. Deploy Lambda Functions
```bash
./deployment/deploy_lambda.sh
```

### 4. Update config.yaml
Update the Lambda ARNs from step 3

### 5. Configure Gateway
```bash
python gateway_config.py
```

### 6. Deploy Agent
```bash
agentcore deploy --agent-file agent.py --name my-chatbot
```

### 7. Test
```bash
python agent.py
```

## Key Files Explained

### **agent.py**
- Main agent using Strands framework
- Defines MCP tools (@tool decorators)
- Handles conversation flow
- Can run locally or deploy to AgentCore Runtime

### **gateway_config.py**
- Registers MCP tools with AgentCore Gateway
- Maps tools to Lambda functions
- Sets up tool schemas and authentication

### **mcp_tools/confluence_mcp.py**
- Lambda function for Confluence API
- Implements: search_confluence, get_confluence_page
- Read-only access via API token

### **mcp_tools/servicenow_mcp.py**
- Lambda function for ServiceNow API
- Implements: search_incidents, get_kb_article
- Read-only access via basic auth

### **config.yaml**
- Model configuration (Claude Sonnet 4.5)
- Lambda ARNs for Gateway
- API endpoints and secret names
- AWS region settings

## Architecture Flow

```
User Message
    ↓
Agent (agent.py) running in AgentCore Runtime
    ↓
Determines if tools needed
    ↓
Calls tool via AgentCore Gateway
    ↓
Gateway routes to Lambda function
    ↓
Lambda calls Confluence/ServiceNow API
    ↓
Results return to Agent
    ↓
Agent synthesizes response
    ↓
Returns to User
```

## Customization

### Change Model
Edit config.yaml:
```yaml
agent:
  model_id: "anthropic.claude-opus-4-1-v2:0"  # Use Opus instead
```

### Add New Tool
1. Create Lambda function in mcp_tools/
2. Register in gateway_config.py
3. Add @tool decorator in agent.py

### Modify Agent Personality
Edit SYSTEM_PROMPT in agent.py

## Cost Breakdown

**Monthly cost for ~1000 requests:**
- Bedrock Runtime: $0.04
- Claude Sonnet: $5-10
- Lambda: <$1
- Secrets Manager: $0.80
- **Total: ~$6-12/month**

## Troubleshooting

**"Tool not found"**
- Check Gateway registration: `python gateway_config.py`

**"Authentication failed"**
- Verify secrets: `aws secretsmanager get-secret-value --secret-id bedrock-agent/confluence-credentials`

**"Lambda timeout"**
- Increase timeout in config.yaml and redeploy

**Empty responses**
- Check CloudWatch Logs: `aws logs tail /aws/lambda/confluence-mcp-tool --follow`

## Resources

- **Complete Guide**: See OVERVIEW.md
- **Starter Toolkit**: https://github.com/aws/bedrock-agentcore-starter-toolkit
- **AWS Docs**: https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
- **Discord**: https://discord.gg/bedrockagentcore-preview

## Support

Questions? Open an issue or ask in Discord!

---

**Built with Amazon Bedrock AgentCore**