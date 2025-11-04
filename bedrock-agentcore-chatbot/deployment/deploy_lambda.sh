#!/bin/bash

# Lambda Deployment Script for MCP Tools
# This script packages and deploys Confluence and ServiceNow Lambda functions

set -e

# Colors for output
GREEN=""
BLUE=""
RED=""
NC=""

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Lambda MCP Tools Deployment${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check prerequisites
if ! command -v aws &> /dev/null; then
    echo -e "${RED}Error: AWS CLI is not installed${NC}"
    exit 1
fi

# Configuration
read -p "Enter AWS Region [us-east-1]: " AWS_REGION
AWS_REGION=${AWS_REGION:-us-east-1}

read -p "Enter Lambda Execution Role ARN: " LAMBDA_ROLE_ARN
if [ -z "$LAMBDA_ROLE_ARN" ]; then
    echo -e "${RED}Error: Lambda Role ARN is required${NC}"
    exit 1
fi

read -p "Enter Confluence Base URL (e.g., https://yourcompany.atlassian.net): " CONFLUENCE_URL
read -p "Enter ServiceNow Base URL (e.g., https://yourinstance.service-now.com): " SERVICENOW_URL

echo -e "\n${GREEN}Deploying Lambda functions...${NC}\n"

cd mcp_tools

# Deploy Confluence Lambda
echo -e "${BLUE}[1/2] Deploying Confluence MCP Tool...${NC}"
zip -q confluence_mcp.zip confluence_mcp.py

aws lambda create-function \
    --function-name confluence-mcp-tool \
    --runtime python3.11 \
    --handler confluence_mcp.lambda_handler \
    --zip-file fileb://confluence_mcp.zip \
    --role "$LAMBDA_ROLE_ARN" \
    --timeout 30 \
    --memory-size 256 \
    --region "$AWS_REGION" \
    --environment Variables="{CONFLUENCE_BASE_URL=$CONFLUENCE_URL,CONFLUENCE_SECRET_NAME=bedrock-agent/confluence-credentials}" \
    2>/dev/null || \
aws lambda update-function-code \
    --function-name confluence-mcp-tool \
    --zip-file fileb://confluence_mcp.zip \
    --region "$AWS_REGION" > /dev/null

aws lambda update-function-configuration \
    --function-name confluence-mcp-tool \
    --environment Variables="{CONFLUENCE_BASE_URL=$CONFLUENCE_URL,CONFLUENCE_SECRET_NAME=bedrock-agent/confluence-credentials}" \
    --region "$AWS_REGION" > /dev/null

CONFLUENCE_ARN=$(aws lambda get-function --function-name confluence-mcp-tool --region "$AWS_REGION" --query 'Configuration.FunctionArn' --output text)
echo -e "${GREEN}[SUCCESS] Confluence Lambda deployed${NC}"
echo -e "  ARN: $CONFLUENCE_ARN\n"

# Deploy ServiceNow Lambda
echo -e "${BLUE}[2/2] Deploying ServiceNow MCP Tool...${NC}"
zip -q servicenow_mcp.zip servicenow_mcp.py

aws lambda create-function \
    --function-name servicenow-mcp-tool \
    --runtime python3.11 \
    --handler servicenow_mcp.lambda_handler \
    --zip-file fileb://servicenow_mcp.zip \
    --role "$LAMBDA_ROLE_ARN" \
    --timeout 30 \
    --memory-size 256 \
    --region "$AWS_REGION" \
    --environment Variables="{SERVICENOW_BASE_URL=$SERVICENOW_URL,SERVICENOW_SECRET_NAME=bedrock-agent/servicenow-credentials}" \
    2>/dev/null || \
aws lambda update-function-code \
    --function-name servicenow-mcp-tool \
    --zip-file fileb://servicenow_mcp.zip \
    --region "$AWS_REGION" > /dev/null

aws lambda update-function-configuration \
    --function-name servicenow-mcp-tool \
    --environment Variables="{SERVICENOW_BASE_URL=$SERVICENOW_URL,SERVICENOW_SECRET_NAME=bedrock-agent/servicenow-credentials}" \
    --region "$AWS_REGION" > /dev/null

SERVICENOW_ARN=$(aws lambda get-function --function-name servicenow-mcp-tool --region "$AWS_REGION" --query 'Configuration.FunctionArn' --output text)
echo -e "${GREEN}[SUCCESS] ServiceNow Lambda deployed${NC}"
echo -e "  ARN: $SERVICENOW_ARN\n"

# Clean up
rm -f confluence_mcp.zip servicenow_mcp.zip

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}Next Steps:${NC}"
echo -e "1. Update config.yaml with the Lambda ARNs:"
echo -e "   confluence_lambda_arn: $CONFLUENCE_ARN"
echo -e "   servicenow_lambda_arn: $SERVICENOW_ARN\n"
echo -e "2. Run gateway configuration:"
echo -e "   python gateway_config.py\n"
echo -e "3. Deploy the agent:"
echo -e "   agentcore deploy --agent-file agent.py --name confluence-servicenow-chatbot\n"