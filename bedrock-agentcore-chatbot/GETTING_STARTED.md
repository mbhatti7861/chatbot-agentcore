# Bedrock AgentCore Chatbot - Complete Package

## Overview

This repository contains a production-ready chatbot implementation using Amazon Bedrock AgentCore with the Strands agents framework. The agent provides read-only access to Confluence and ServiceNow through MCP (Model Context Protocol) tools deployed as AWS Lambda functions via AgentCore Gateway.

## Technology Stack

- **Agent Framework**: Strands (Anthropic)
- **Runtime Environment**: Amazon Bedrock AgentCore Runtime (serverless)
- **Language Model**: Claude Sonnet 4.5
- **Tool Integration**: AgentCore Gateway with Lambda targets
- **Programming Language**: Python 3.11
- **Deployment Tool**: bedrock-agentcore-starter-toolkit
- **Infrastructure**: AWS Lambda, Secrets Manager, CloudWatch

## Repository Structure

```
bedrock-agentcore-chatbot/
├── PROJECT_SUMMARY.md           # High-level project overview
├── OVERVIEW.md                  # Comprehensive technical documentation
├── README.md                    # Standard repository README
├── QUICKSTART.md                # Quick reference guide
├── DEPLOYMENT_CHECKLIST.md      # Step-by-step deployment guide
├── agent.py                     # Main Strands agent implementation
├── gateway_config.py            # Gateway and tool registration
├── config.yaml                  # Centralized configuration
├── requirements.txt             # Python dependencies
├── LICENSE                      # Apache 2.0 license
├── .gitignore                   # Git ignore rules
├── deployment/                  # Deployment automation scripts
│   ├── setup_secrets.sh        # AWS Secrets Manager setup
│   └── deploy_lambda.sh        # Lambda function deployment
└── mcp_tools/                   # Lambda-based MCP tool implementations
    ├── confluence_mcp.py       # Confluence API integration
    └── servicenow_mcp.py       # ServiceNow API integration
```

## Key Features

- **Serverless Architecture**: Zero infrastructure management with AgentCore Runtime
- **Secure Integration**: Read-only API access with credentials stored in AWS Secrets Manager
- **Scalable Design**: Lambda-based tools scale automatically with demand
- **Simplified Deployment**: Single CLI command deployment via starter toolkit
- **Production Ready**: Built-in error handling, logging, and monitoring

## Architecture

The system follows a modular architecture:

1. **AgentCore Runtime**: Hosts the Strands agent (agent.py)
2. **AgentCore Gateway**: Manages MCP tool routing and authentication
3. **Lambda Functions**: Execute API calls to external services
4. **External Services**: Confluence and ServiceNow (read-only access)

Request flow: User → Runtime → Gateway → Lambda → External API → Response

## Documentation

- **PROJECT_SUMMARY.md**: Executive summary with architecture diagram
- **OVERVIEW.md**: Detailed technical documentation (27KB)
- **README.md**: Quick start and deployment instructions
- **QUICKSTART.md**: 5-minute quick reference
- **DEPLOYMENT_CHECKLIST.md**: Comprehensive deployment checklist

## Deployment Process

1. Install bedrock-agentcore-starter-toolkit
2. Configure AWS Secrets Manager with API credentials
3. Deploy Lambda functions for MCP tools
4. Register tools with AgentCore Gateway
5. Deploy agent to AgentCore Runtime
6. Test and validate functionality

Estimated deployment time: 15-20 minutes

## Cost Estimate

Monthly operational costs for moderate usage (1,000 requests):
- AgentCore Runtime: $0.04
- Claude Sonnet 4.5: $5-10
- AWS Lambda: <$1
- AWS Secrets Manager: $0.80
- **Total**: Approximately $6-12 per month

## Security Model

- Read-only API credentials with minimal permissions
- Credentials encrypted in AWS Secrets Manager
- Least-privilege IAM roles for Lambda functions
- All API communications over HTTPS/TLS
- Lambda function isolation per tool

## Prerequisites

- AWS Account with Bedrock AgentCore access
- AWS CLI configured with appropriate credentials
- Python 3.11 or later
- Confluence instance with API token access
- ServiceNow instance with read-only account credentials
- IAM permissions to create Lambda functions and secrets

## Support and Resources

- Complete documentation in OVERVIEW.md
- AWS Bedrock AgentCore Documentation: https://docs.aws.amazon.com/bedrock/
- Starter Toolkit: https://github.com/aws/bedrock-agentcore-starter-toolkit
- MCP Protocol Specification: https://spec.modelcontextprotocol.io/
- Discord Community: https://discord.gg/bedrockagentcore-preview

## License

Apache License 2.0 - See LICENSE file for details

## Maintenance

- Review CloudWatch logs regularly for errors
- Rotate API credentials quarterly
- Update agent logic as requirements evolve
- Monitor costs and optimize as needed
- Keep dependencies updated for security patches

---

For detailed implementation guidance, refer to OVERVIEW.md.
For quick deployment, follow DEPLOYMENT_CHECKLIST.md.