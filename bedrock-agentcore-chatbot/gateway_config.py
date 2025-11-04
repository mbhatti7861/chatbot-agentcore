"""
AgentCore Gateway Configuration

This script configures the AgentCore Gateway to connect your agent's MCP tools
to Lambda function implementations.

Run: python gateway_config.py
"""

import boto3
import json
import yaml
from typing import Dict, List, Any

# Initialize AWS clients
bedrock_agent = boto3.client('bedrock-agent')
bedrock_runtime = boto3.client('bedrock-agent-runtime')


class GatewayConfigurator:
    """Manages AgentCore Gateway configuration for MCP tools."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize with configuration from YAML file."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.agent_id = self.config.get('agent', {}).get('agent_id')
        self.gateway_id = None
    
    def create_gateway(self) -> str:
        """
        Create an AgentCore Gateway instance.
        
        Returns:
            Gateway ID
        """
        try:
            response = bedrock_agent.create_agent_gateway(
                gatewayName='confluence-servicenow-gateway',
                description='MCP Gateway for Confluence and ServiceNow tools',
                gatewayType='MCP_SERVER'
            )
            
            self.gateway_id = response['gatewayId']
            print(f"Created Gateway: {self.gateway_id}")
            return self.gateway_id
        
        except bedrock_agent.exceptions.ConflictException:
            # Gateway already exists, list and use existing
            response = bedrock_agent.list_agent_gateways()
            for gateway in response['gateways']:
                if gateway['gatewayName'] == 'confluence-servicenow-gateway':
                    self.gateway_id = gateway['gatewayId']
                    print(f"[OK] Using existing Gateway: {self.gateway_id}")
                    return self.gateway_id
            raise
    
    def register_confluence_tools(self):
        """Register Confluence MCP tools with the Gateway."""
        
        # Tool 1: search_confluence
        search_tool = {
            "name": "search_confluence",
            "description": (
                "Search Confluence for internal documentation, wiki pages, guides, "
                "and company knowledge. Use this when users ask about documentation, "
                "policies, procedures, or team information."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search keywords to find relevant Confluence pages"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 20
                    }
                },
                "required": ["query"]
            }
        }
        
        # Tool 2: get_confluence_page
        get_page_tool = {
            "name": "get_confluence_page",
            "description": (
                "Retrieve the full content of a specific Confluence page by its ID. "
                "Use this after searching to get detailed page content."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "page_id": {
                        "type": "string",
                        "description": "The Confluence page ID to retrieve"
                    }
                },
                "required": ["page_id"]
            }
        }
        
        # Register both tools with Lambda target
        lambda_arn = self.config['mcp_tools']['confluence_lambda_arn']
        
        self._register_tool_with_lambda(search_tool, lambda_arn)
        self._register_tool_with_lambda(get_page_tool, lambda_arn)
        
        print("[OK] Registered Confluence tools (search, get_page)")
    
    def register_servicenow_tools(self):
        """Register ServiceNow MCP tools with the Gateway."""
        
        # Tool 1: search_servicenow_incidents
        search_incidents_tool = {
            "name": "search_servicenow_incidents",
            "description": (
                "Search ServiceNow for incidents, support tickets, and known issues. "
                "Use this when users ask about system problems, outages, or tickets."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search keywords to find incidents"
                    },
                    "priority": {
                        "type": "string",
                        "description": "Filter by priority level",
                        "enum": ["1", "2", "3", "4"],
                        "enumDescription": {
                            "1": "Critical",
                            "2": "High",
                            "3": "Medium",
                            "4": "Low"
                        }
                    },
                    "state": {
                        "type": "string",
                        "description": "Filter by incident state",
                        "enum": ["New", "In Progress", "Resolved", "Closed"]
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results",
                        "default": 10,
                        "minimum": 1,
                        "maximum": 50
                    }
                },
                "required": ["query"]
            }
        }
        
        # Tool 2: get_servicenow_kb_article
        get_kb_tool = {
            "name": "get_servicenow_kb_article",
            "description": (
                "Retrieve a ServiceNow knowledge base article by its ID. "
                "Use this to get troubleshooting guides and detailed documentation."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "article_id": {
                        "type": "string",
                        "description": "The KB article ID (e.g., KB0010001)"
                    }
                },
                "required": ["article_id"]
            }
        }
        
        # Register both tools with Lambda target
        lambda_arn = self.config['mcp_tools']['servicenow_lambda_arn']
        
        self._register_tool_with_lambda(search_incidents_tool, lambda_arn)
        self._register_tool_with_lambda(get_kb_tool, lambda_arn)
        
        print("[OK] Registered ServiceNow tools (search_incidents, get_kb_article)")
    
    def _register_tool_with_lambda(self, tool_def: Dict[str, Any], lambda_arn: str):
        """
        Register a single tool with the Gateway using Lambda target.
        
        Args:
            tool_def: Tool definition with name, description, and schema
            lambda_arn: ARN of the Lambda function to invoke
        """
        try:
            bedrock_agent.create_agent_action_group(
                agentId=self.agent_id if self.agent_id else 'DRAFT',
                agentVersion='DRAFT',
                actionGroupName=tool_def['name'],
                description=tool_def['description'],
                actionGroupState='ENABLED',
                actionGroupExecutor={
                    'lambda': lambda_arn
                },
                apiSchema={
                    'payload': json.dumps({
                        'openapi': '3.0.0',
                        'info': {
                            'title': f"{tool_def['name']} API",
                            'version': '1.0.0'
                        },
                        'paths': {
                            f"/{tool_def['name']}": {
                                'post': {
                                    'description': tool_def['description'],
                                    'operationId': tool_def['name'],
                                    'requestBody': {
                                        'required': True,
                                        'content': {
                                            'application/json': {
                                                'schema': tool_def['inputSchema']
                                            }
                                        }
                                    },
                                    'responses': {
                                        '200': {
                                            'description': 'Success',
                                            'content': {
                                                'application/json': {
                                                    'schema': {
                                                        'type': 'object'
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    })
                }
            )
            print(f"  [SUCCESS] Registered: {tool_def['name']}")
        
        except Exception as e:
            print(f"  [FAILED] Failed to register {tool_def['name']}: {str(e)}")
    
    def associate_with_agent(self):
        """Associate the Gateway with the agent."""
        if not self.agent_id:
            print("[WARNING]  No agent_id configured. Gateway created but not associated.")
            print("    Update config.yaml with agent_id and run again.")
            return
        
        try:
            bedrock_agent.update_agent(
                agentId=self.agent_id,
                agentResourceRoleArn=self._get_agent_role_arn(),
                idleSessionTTLInSeconds=3600
            )
            print(f"[OK] Associated Gateway with Agent: {self.agent_id}")
        
        except Exception as e:
            print(f"[ERROR] Failed to associate Gateway: {str(e)}")
    
    def _get_agent_role_arn(self) -> str:
        """Get or create IAM role for the agent."""
        # This should return the ARN of an IAM role with permissions to:
        # - Invoke Lambda functions
        # - Access Bedrock models
        # In production, create this role via IAM or Terraform
        
        # Placeholder - replace with actual role ARN
        account_id = boto3.client('sts').get_caller_identity()['Account']
        return f"arn:aws:iam::{account_id}:role/BedrockAgentRole"
    
    def setup_all(self):
        """Complete Gateway setup - create and register all tools."""
        print("\n" + "=" * 70)
        print("AgentCore Gateway Setup")
        print("=" * 70 + "\n")
        
        # Step 1: Create Gateway
        print("Step 1: Creating Gateway...")
        self.create_gateway()
        print()
        
        # Step 2: Register Confluence tools
        print("Step 2: Registering Confluence tools...")
        self.register_confluence_tools()
        print()
        
        # Step 3: Register ServiceNow tools
        print("Step 3: Registering ServiceNow tools...")
        self.register_servicenow_tools()
        print()
        
        # Step 4: Associate with agent
        print("Step 4: Associating Gateway with Agent...")
        self.associate_with_agent()
        print()
        
        print("=" * 70)
        print("[OK] Gateway setup complete!")
        print("=" * 70)
        print(f"\nGateway ID: {self.gateway_id}")
        print("\nNext steps:")
        print("1. Deploy your agent: agentcore deploy --agent-file agent.py")
        print("2. Test the agent: python agent.py")
        print()


def main():
    """Run the Gateway configuration."""
    configurator = GatewayConfigurator()
    configurator.setup_all()


if __name__ == "__main__":
    main()