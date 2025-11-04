# Documentation Index

This repository contains comprehensive documentation for the Bedrock AgentCore Chatbot implementation. Please refer to the appropriate document based on your needs.

## Quick Navigation

### For First-Time Users
1. **Start here**: [GETTING_STARTED.md](GETTING_STARTED.md) - Overview of the project and prerequisites
2. **Next**: [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md) - Step-by-step deployment guide

### For Technical Implementation
1. [OVERVIEW.md](OVERVIEW.md) - Complete technical documentation (27KB)
2. [README.md](README.md) - Standard repository documentation
3. [agent.py](agent.py) - Main agent implementation
4. [gateway_config.py](gateway_config.py) - Gateway configuration

### For Quick Reference
1. [QUICKSTART.md](QUICKSTART.md) - 5-minute quick reference guide
2. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - High-level summary with architecture

## Documentation Files

| File | Purpose | Audience | Length |
|------|---------|----------|--------|
| GETTING_STARTED.md | Project overview and prerequisites | All users | 5KB |
| DEPLOYMENT_CHECKLIST.md | Step-by-step deployment | Operations/DevOps | 7KB |
| OVERVIEW.md | Complete technical documentation | Developers | 27KB |
| README.md | Repository documentation | All users | 5KB |
| QUICKSTART.md | Quick reference guide | All users | 4KB |
| PROJECT_SUMMARY.md | Executive summary | Management/Leadership | 10KB |

## Implementation Files

| File | Purpose | Description |
|------|---------|-------------|
| agent.py | Main agent | Strands agent with MCP tool definitions |
| gateway_config.py | Gateway setup | Tool registration and Lambda mapping |
| config.yaml | Configuration | Centralized settings |
| requirements.txt | Dependencies | Python package requirements |

## Tool Implementations

| File | Purpose | API Integration |
|------|---------|-----------------|
| mcp_tools/confluence_mcp.py | Confluence tool | Atlassian Confluence REST API v2 |
| mcp_tools/servicenow_mcp.py | ServiceNow tool | ServiceNow Table API |

## Deployment Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| deployment/setup_secrets.sh | Secrets Manager setup | `./deployment/setup_secrets.sh` |
| deployment/deploy_lambda.sh | Lambda deployment | `./deployment/deploy_lambda.sh` |

## Recommended Reading Order

### For Deployment
1. GETTING_STARTED.md - Understand the project
2. DEPLOYMENT_CHECKLIST.md - Follow deployment steps
3. OVERVIEW.md (reference as needed) - Technical details

### For Development
1. PROJECT_SUMMARY.md - Architecture overview
2. OVERVIEW.md - Detailed implementation guide
3. agent.py - Review agent code
4. mcp_tools/*.py - Review tool implementations

### For Operations
1. DEPLOYMENT_CHECKLIST.md - Deployment process
2. README.md - Operational commands
3. QUICKSTART.md - Quick reference

## Support Resources

- **Issues**: Open GitHub issues for bugs or questions
- **AWS Documentation**: https://docs.aws.amazon.com/bedrock/
- **Starter Toolkit**: https://github.com/aws/bedrock-agentcore-starter-toolkit
- **Discord Community**: https://discord.gg/bedrockagentcore-preview

## Version Information

- **Agent Framework**: Strands
- **Model**: Claude Sonnet 4.5
- **Runtime**: Amazon Bedrock AgentCore
- **Python Version**: 3.11+
- **License**: Apache 2.0

---

Last updated: November 2025