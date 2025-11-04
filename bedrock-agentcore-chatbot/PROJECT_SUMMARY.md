# Bedrock AgentCore Chatbot - Project Summary

## What You Have

A **production-ready chatbot** using Amazon Bedrock AgentCore that can search Confluence and ServiceNow using the **Strands agents framework** and **MCP tools via AgentCore Gateway** with **Lambda function targets**.

## Key Features

- **Serverless** - Zero infrastructure management with AgentCore Runtime
- **Secure** - Read-only API access, credentials in Secrets Manager
- **Scalable** - Lambda-based MCP tools scale automatically
- **Simple** - Deploy with starter toolkit CLI
- **Production-Ready** - Error handling, logging, monitoring built-in  

## Technology Stack

- **Agent Framework**: Strands (from Anthropic)
- **Runtime**: Amazon Bedrock AgentCore Runtime (serverless)
- **Model**: Claude Sonnet 4.5
- **Gateway**: AgentCore Gateway (MCP server)
- **Tools**: Lambda functions (Python 3.11)
- **Secrets**: AWS Secrets Manager
- **Deployment**: bedrock-agentcore-starter-toolkit

## Files Overview

| File | Purpose | Key Info |
|------|---------|----------|
| `OVERVIEW.md` | Complete guide | **READ THIS FIRST** - Comprehensive documentation |
| `README.md` | Quick start | Setup and deployment instructions |
| `QUICKSTART.md` | 5-min guide | Fastest path to deployment |
| `DEPLOYMENT_CHECKLIST.md` | Step-by-step | Checkbox list for deployment |
| `agent.py` | Main agent | Strands agent with MCP tool definitions |
| `gateway_config.py` | Gateway setup | Registers tools with Lambda targets |
| `config.yaml` | Configuration | All settings in one place |
| `mcp_tools/confluence_mcp.py` | Confluence tool | Lambda for Confluence API |
| `mcp_tools/servicenow_mcp.py` | ServiceNow tool | Lambda for ServiceNow API |
| `deployment/setup_secrets.sh` | Secrets setup | Creates Secrets Manager entries |
| `deployment/deploy_lambda.sh` | Lambda deploy | Deploys both Lambda functions |

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                           USER                                   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Chat Message
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  BEDROCK AGENTCORE RUNTIME                       │
│                     (Serverless, Managed)                        │
│                                                                  │
│   ┌──────────────────────────────────────────────────────┐     │
│   │        agent.py (Strands Framework)                  │     │
│   │                                                       │     │
│   │  • Claude Sonnet 4.5 Model                          │     │
│   │  • Conversation Management                          │     │
│   │  • Tool Orchestration                               │     │
│   │  • Response Generation                              │     │
│   └──────────────────────┬───────────────────────────────┘     │
│                          │                                      │
└──────────────────────────┼──────────────────────────────────────┘
                           │
                           │ Tool Invocation
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              AGENTCORE GATEWAY (MCP Server)                      │
│                  (Managed by AWS)                                │
│                                                                  │
│  Routes tool calls to Lambda targets                            │
│  Handles authentication & credential passing                    │
│  Provides tool discovery to agent                               │
│                                                                  │
│  ┌─────────────────────────┐    ┌─────────────────────────┐   │
│  │   Confluence MCP Tool   │    │  ServiceNow MCP Tool    │   │
│  │   Lambda Target         │    │  Lambda Target          │   │
│  └──────────┬──────────────┘    └──────────┬──────────────┘   │
└─────────────┼──────────────────────────────┼──────────────────┘
              │                              │
              │ API Call (HTTPS)             │ API Call (HTTPS)
              ▼                              ▼
    ┌──────────────────┐           ┌──────────────────┐
    │   AWS Lambda     │           │   AWS Lambda     │
    │                  │           │                  │
    │ confluence_mcp   │           │ servicenow_mcp   │
    │ - search         │           │ - search         │
    │ - get_page       │           │ - get_article    │
    │                  │           │                  │
    │ Credentials from │           │ Credentials from │
    │ Secrets Manager  │           │ Secrets Manager  │
    └────────┬─────────┘           └────────┬─────────┘
             │                              │
             │                              │
             ▼                              ▼
    ┌──────────────────┐           ┌──────────────────┐
    │  Confluence API  │           │  ServiceNow API  │
    │  (Read-only)     │           │  (Read-only)     │
    └──────────────────┘           └──────────────────┘
```

## Request Flow Example

**User asks**: "Find documentation about AWS deployment"

1. **AgentCore Runtime** receives message
2. **Agent (agent.py)** processes with Claude Sonnet 4.5
3. Agent determines it needs the `search_confluence` tool
4. **AgentCore Gateway** routes call to Confluence Lambda
5. **Lambda function** retrieves API token from Secrets Manager
6. Lambda calls **Confluence REST API** with search query
7. Confluence returns search results
8. Lambda formats response in MCP format
9. Gateway returns results to Agent
10. **Agent synthesizes** natural language response with links
11. Response returned to user

**Total time**: ~3-5 seconds

## Deployment Summary

### One-Time Setup (15 minutes)
1. Install starter toolkit
2. Create Secrets Manager secrets
3. Deploy Lambda functions
4. Configure Gateway
5. Deploy agent to Runtime

### Ongoing Operations
- Monitor CloudWatch logs
- Rotate credentials quarterly
- Update agent logic as needed
- Add new tools when required

## Cost Estimate

For **1,000 requests/month**:
- AgentCore Runtime: $0.04
- Claude Sonnet: $5-10
- Lambda: <$1
- Secrets Manager: $0.80
- **Total: ~$6-12/month**

## Security Model

- **Read-Only Access** - API credentials can only read data
- **Secrets Management** - Credentials encrypted in Secrets Manager
- **Least Privilege** - Lambda roles have minimal permissions
- **Network Security** - All calls over HTTPS/TLS
- **Isolation** - Each tool in separate Lambda function  

## What Makes This Different

Using the **AgentCore Starter Toolkit** vs building from scratch:

| Traditional Approach | With Starter Toolkit |
|---------------------|---------------------|
| Manage EC2/ECS/EKS | Serverless runtime |
| Configure load balancers | Auto-scaling built-in |
| Set up VPCs, subnets | Managed infrastructure |
| Implement auth | AgentCore Identity |
| Build MCP server | AgentCore Gateway |
| Days to deploy | Minutes to deploy |

## Next Steps

1. **Read OVERVIEW.md** - Detailed documentation
2. **Follow DEPLOYMENT_CHECKLIST.md** - Step-by-step deployment
3. **Customize agent.py** - Adjust personality and behavior
4. **Add more tools** - Extend with Jira, Slack, GitHub, etc.
5. **Build UI** - Create web interface with Streamlit/Gradio

## Support Resources

- **Documentation**: See OVERVIEW.md
- **Starter Toolkit**: https://github.com/aws/bedrock-agentcore-starter-toolkit
- **AWS Docs**: https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
- **Discord**: https://discord.gg/bedrockagentcore-preview
- **Issues**: Open GitHub issue in your repo

## Success Metrics

After deployment, you should achieve:
- Less than 5 second response time
- Greater than 95% tool success rate
- Less than $15/month operational cost
- Zero infrastructure management
- Production-ready reliability

---

**Ready to deploy?** Start with DEPLOYMENT_CHECKLIST.md

**Questions?** Read OVERVIEW.md for detailed explanations

**Quick test?** Run `python agent.py` after setup