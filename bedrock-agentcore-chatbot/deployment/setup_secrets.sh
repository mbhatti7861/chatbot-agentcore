#!/bin/bash

# Setup Secrets Script
# Creates AWS Secrets Manager secrets for Confluence and ServiceNow credentials

set -e

GREEN=""
BLUE=""
RED=""
YELLOW=""
NC=""

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}AWS Secrets Manager Setup${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo -e "${RED}Error: AWS CLI is not installed${NC}"
    exit 1
fi

# Get AWS region
read -p "Enter AWS Region [us-east-1]: " AWS_REGION
AWS_REGION=${AWS_REGION:-us-east-1}

echo -e "\n${YELLOW}Setting up Confluence credentials...${NC}"
read -p "Confluence API Token: " CONFLUENCE_TOKEN
read -p "Confluence Email: " CONFLUENCE_EMAIL

# Create Confluence secret
echo -e "${BLUE}Creating Confluence secret...${NC}"
aws secretsmanager create-secret \
    --name bedrock-agent/confluence-credentials \
    --description "Confluence API credentials for Bedrock Agent" \
    --secret-string "{\"api_token\":\"$CONFLUENCE_TOKEN\",\"email\":\"$CONFLUENCE_EMAIL\"}" \
    --region "$AWS_REGION" \
    2>/dev/null && echo -e "${GREEN}[SUCCESS] Confluence secret created${NC}" || \
aws secretsmanager update-secret \
    --secret-id bedrock-agent/confluence-credentials \
    --secret-string "{\"api_token\":\"$CONFLUENCE_TOKEN\",\"email\":\"$CONFLUENCE_EMAIL\"}" \
    --region "$AWS_REGION" > /dev/null && echo -e "${GREEN}[SUCCESS] Confluence secret updated${NC}"

echo -e "\n${YELLOW}Setting up ServiceNow credentials...${NC}"
read -p "ServiceNow Username: " SNOW_USERNAME
read -s -p "ServiceNow Password: " SNOW_PASSWORD
echo

# Create ServiceNow secret
echo -e "${BLUE}Creating ServiceNow secret...${NC}"
aws secretsmanager create-secret \
    --name bedrock-agent/servicenow-credentials \
    --description "ServiceNow API credentials for Bedrock Agent" \
    --secret-string "{\"username\":\"$SNOW_USERNAME\",\"password\":\"$SNOW_PASSWORD\"}" \
    --region "$AWS_REGION" \
    2>/dev/null && echo -e "${GREEN}[SUCCESS] ServiceNow secret created${NC}" || \
aws secretsmanager update-secret \
    --secret-id bedrock-agent/servicenow-credentials \
    --secret-string "{\"username\":\"$SNOW_USERNAME\",\"password\":\"$SNOW_PASSWORD\"}" \
    --region "$AWS_REGION" > /dev/null && echo -e "${GREEN}[SUCCESS] ServiceNow secret updated${NC}"

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Secrets Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}Created/Updated Secrets:${NC}"
echo -e "  • bedrock-agent/confluence-credentials"
echo -e "  • bedrock-agent/servicenow-credentials\n"

echo -e "${BLUE}Next Step:${NC}"
echo -e "  Deploy Lambda functions with: ./deployment/deploy_lambda.sh\n"