# Deployment Checklist

Use this checklist to deploy your Bedrock AgentCore chatbot step-by-step.

## Prerequisites

- [ ] AWS Account with Bedrock AgentCore access enabled
- [ ] AWS CLI installed and configured (`aws sts get-caller-identity`)
- [ ] Python 3.11+ installed (`python --version`)
- [ ] Confluence instance with admin access for API token
- [ ] ServiceNow instance with read-only account
- [ ] IAM role for Lambda execution (or ability to create one)

## Step 1: Environment Setup

- [ ] Clone/download this repository
- [ ] Navigate to project directory: `cd bedrock-agentcore-chatbot`
- [ ] Install starter toolkit: `pip install bedrock-agentcore-starter-toolkit`
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Verify installation: `agentcore --version`

## Step 2: API Credentials

### Confluence
- [ ] Log into Confluence as admin
- [ ] Generate API token: Account Settings → Security → Create API Token
- [ ] Note down: API token and email address

### ServiceNow
- [ ] Create/use read-only service account
- [ ] Verify account has permissions:
  - [ ] Read incidents (incident table)
  - [ ] Read knowledge base (kb_knowledge table)
- [ ] Note down: Username and password

## Step 3: AWS Secrets Setup

- [ ] Run setup script: `./deployment/setup_secrets.sh`
  - [ ] Enter AWS region (e.g., us-east-1)
  - [ ] Enter Confluence API token
  - [ ] Enter Confluence email
  - [ ] Enter ServiceNow username
  - [ ] Enter ServiceNow password
- [ ] Verify secrets created:
  ```bash
  aws secretsmanager list-secrets --region us-east-1
  ```

## Step 4: Configuration

- [ ] Open `config.yaml`
- [ ] Update Confluence base_url (e.g., https://yourcompany.atlassian.net)
- [ ] Update ServiceNow base_url (e.g., https://yourinstance.service-now.com)
- [ ] Update AWS region if not us-east-1
- [ ] Save changes

## Step 5: IAM Role for Lambda

Option A - Create new role:
- [ ] Go to AWS IAM Console
- [ ] Create new role for Lambda
- [ ] Attach policies:
  - [ ] AWSLambdaBasicExecutionRole
  - [ ] Custom policy for Secrets Manager (see below)
- [ ] Note ARN: `arn:aws:iam::ACCOUNT:role/BedrockAgentLambdaRole`

Option B - Use existing role:
- [ ] Verify role has Secrets Manager read permissions
- [ ] Note role ARN

**Secrets Manager Policy**:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "secretsmanager:GetSecretValue",
      "Resource": "arn:aws:secretsmanager:*:*:secret:bedrock-agent/*"
    }
  ]
}
```

## Step 6: Deploy Lambda Functions

- [ ] Run deployment script: `./deployment/deploy_lambda.sh`
  - [ ] Enter AWS region
  - [ ] Enter Lambda execution role ARN (from Step 5)
  - [ ] Enter Confluence base URL
  - [ ] Enter ServiceNow base URL
- [ ] Note the Lambda ARNs output by the script
- [ ] Update `config.yaml` with Lambda ARNs:
  ```yaml
  mcp_tools:
    confluence_lambda_arn: "arn:aws:lambda:..."
    servicenow_lambda_arn: "arn:aws:lambda:..."
  ```

## Step 7: Test Lambda Functions

Test Confluence Lambda:
```bash
aws lambda invoke \
  --function-name confluence-mcp-tool \
  --payload '{"actionGroup":"search_confluence","parameters":[{"name":"query","value":"test"}]}' \
  /tmp/response.json
cat /tmp/response.json
```

Test ServiceNow Lambda:
```bash
aws lambda invoke \
  --function-name servicenow-mcp-tool \
  --payload '{"actionGroup":"search_servicenow_incidents","parameters":[{"name":"query","value":"test"}]}' \
  /tmp/response.json
cat /tmp/response.json
```

- [ ] Verify both Lambdas return success responses
- [ ] If errors, check CloudWatch Logs

## Step 8: Configure Gateway

- [ ] Run: `python gateway_config.py`
- [ ] Verify output shows:
  - [ ] Gateway created
  - [ ] Confluence tools registered
  - [ ] ServiceNow tools registered
- [ ] Note Gateway ID from output

## Step 9: Deploy Agent to Runtime

Deploy to AgentCore Runtime:
```bash
agentcore deploy \
  --agent-file agent.py \
  --name confluence-servicenow-chatbot \
  --runtime python3.11 \
  --memory 512 \
  --timeout 300 \
  --region us-east-1
```

- [ ] Deployment successful
- [ ] Note agent endpoint URL
- [ ] Note agent ID (update in config.yaml if needed)

## Step 10: Test the Agent

### Local Testing
```bash
python agent.py
```
- [ ] Agent starts successfully
- [ ] Try query: "Search Confluence for AWS"
- [ ] Verify tool calls work
- [ ] Try query: "Find ServiceNow incidents about auth"

### Remote Testing (via CLI)
```bash
agentcore invoke \
  --agent-name confluence-servicenow-chatbot \
  --message "Search Confluence for deployment guides"
```
- [ ] Response received
- [ ] Tools were called (check for tool usage in output)

## Step 11: Monitoring Setup

- [ ] Open CloudWatch Console
- [ ] Check Lambda logs:
  - [ ] `/aws/lambda/confluence-mcp-tool`
  - [ ] `/aws/lambda/servicenow-mcp-tool`
- [ ] Set up CloudWatch alarms (optional):
  - [ ] Lambda errors
  - [ ] Lambda throttles
  - [ ] High duration

## Step 12: Production Readiness

- [ ] Review security:
  - [ ] API credentials are read-only
  - [ ] Secrets properly secured
  - [ ] IAM roles follow least privilege
- [ ] Set up monitoring alerts
- [ ] Document any customizations
- [ ] Create runbook for operations team
- [ ] Schedule credential rotation (90 days)

## Common Issues

**Issue**: Lambda can't read secrets
- **Fix**: Check IAM role has `secretsmanager:GetSecretValue` permission

**Issue**: Gateway registration fails
- **Fix**: Ensure agent_id is set in config.yaml, or leave blank for first deployment

**Issue**: Agent doesn't call tools
- **Fix**: Check Gateway is properly associated with agent

**Issue**: API authentication failures
- **Fix**: Verify credentials in Secrets Manager are correct, test manually with curl

**Issue**: Timeout errors
- **Fix**: Increase Lambda timeout to 60 seconds, check network connectivity

## Success Criteria

Your deployment is successful when:
- [x] Agent responds to queries
- [x] Confluence search returns results
- [x] ServiceNow search returns results
- [x] No errors in CloudWatch Logs
- [x] Response time < 10 seconds

## Next Steps

- [ ] Add more MCP tools (Jira, Slack, etc.)
- [ ] Implement conversation memory
- [ ] Create web UI
- [ ] Set up CI/CD pipeline
- [ ] Enable production monitoring
- [ ] Train team on usage

## Cost Tracking

Monitor your AWS costs:
- [ ] Set up AWS Budget alert ($20/month)
- [ ] Review Lambda invocations weekly
- [ ] Review Bedrock token usage
- [ ] Optimize if costs exceed budget

---

**Deployment Date**: _____________

**Deployed By**: _____________

**Environment**: [ ] Dev  [ ] Staging  [ ] Production

**Notes**: