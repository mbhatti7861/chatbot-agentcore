"""
ServiceNow MCP Tool - Lambda Function for AgentCore Gateway

This Lambda function implements MCP tool endpoints for ServiceNow read-only access.
Deployed as a Lambda target for AgentCore Gateway.
"""

import json
import os
import boto3
import requests
from typing import Dict, Any, Optional

# AWS clients
secrets_manager = boto3.client('secretsmanager')


def get_credentials() -> Dict[str, str]:
    """Retrieve ServiceNow API credentials from Secrets Manager."""
    secret_name = os.environ['SERVICENOW_SECRET_NAME']
    response = secrets_manager.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])


def search_incidents(
    query: str,
    priority: Optional[str] = None,
    state: Optional[str] = None,
    limit: int = 10
) -> Dict[str, Any]:
    """
    Search ServiceNow incidents.
    
    Args:
        query: Search keywords
        priority: Filter by priority (1-4)
        state: Filter by state
        limit: Maximum results
    
    Returns:
        MCP-formatted response with incidents
    """
    try:
        creds = get_credentials()
        base_url = os.environ['SERVICENOW_BASE_URL']
        
        # Build query
        query_parts = [f"short_descriptionLIKE{query}"]
        
        if priority:
            query_parts.append(f"priority={priority}")
        
        if state:
            state_map = {
                'New': '1',
                'In Progress': '2',
                'Resolved': '6',
                'Closed': '7'
            }
            query_parts.append(f"state={state_map.get(state, '1')}")
        
        # Make API request
        endpoint = f"{base_url}/api/now/table/incident"
        params = {
            'sysparm_query': '^'.join(query_parts),
            'sysparm_limit': limit,
            'sysparm_display_value': 'true',
            'sysparm_fields': 'number,short_description,priority,state,opened_at,assigned_to,sys_updated_on'
        }
        
        response = requests.get(
            endpoint,
            auth=(creds['username'], creds['password']),
            headers={'Content-Type': 'application/json'},
            params=params,
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        incidents = []
        
        priority_map = {'1': 'Critical', '2': 'High', '3': 'Medium', '4': 'Low'}
        
        for inc in data.get('result', []):
            incidents.append({
                'number': inc.get('number', ''),
                'description': inc.get('short_description', ''),
                'priority': priority_map.get(inc.get('priority', ''), 'Unknown'),
                'state': inc.get('state', ''),
                'opened_at': inc.get('opened_at', ''),
                'assigned_to': inc.get('assigned_to', 'Unassigned'),
                'last_updated': inc.get('sys_updated_on', '')
            })
        
        return {
            'success': True,
            'incidents': incidents,
            'count': len(incidents),
            'query': query
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def get_kb_article(article_id: str) -> Dict[str, Any]:
    """
    Retrieve ServiceNow knowledge base article.
    
    Args:
        article_id: KB article ID (e.g., KB0010001)
    
    Returns:
        MCP-formatted response with article content
    """
    try:
        creds = get_credentials()
        base_url = os.environ['SERVICENOW_BASE_URL']
        
        endpoint = f"{base_url}/api/now/table/kb_knowledge"
        params = {
            'sysparm_query': f"number={article_id}",
            'sysparm_display_value': 'true',
            'sysparm_fields': 'number,short_description,text,article_type,author,sys_created_on'
        }
        
        response = requests.get(
            endpoint,
            auth=(creds['username'], creds['password']),
            headers={'Content-Type': 'application/json'},
            params=params,
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        results = data.get('result', [])
        
        if not results:
            return {
                'success': False,
                'error': f"Article not found: {article_id}"
            }
        
        article = results[0]
        
        # Clean HTML
        import re
        content = article.get('text', '')
        content_clean = re.sub('<[^<]+?>', '', content)
        content_clean = re.sub(r'\s+', ' ', content_clean).strip()
        
        return {
            'success': True,
            'article': {
                'number': article.get('number', ''),
                'title': article.get('short_description', ''),
                'content': content_clean[:5000],  # Limit length
                'type': article.get('article_type', ''),
                'author': article.get('author', ''),
                'created_at': article.get('sys_created_on', '')
            }
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler for ServiceNow MCP tool.
    Receives requests from AgentCore Gateway and routes to appropriate function.
    
    Args:
        event: Gateway invocation event with action and parameters
        context: Lambda context
    
    Returns:
        MCP tool response
    """
    print(f"Received event: {json.dumps(event)}")
    
    try:
        # Extract action
        action = event.get('actionGroup', event.get('function', ''))
        
        # Extract parameters
        parameters = event.get('parameters', [])
        params_dict = {}
        
        if isinstance(parameters, list):
            for param in parameters:
                params_dict[param['name']] = param['value']
        else:
            params_dict = parameters
        
        # Route to function
        if action == 'search_servicenow_incidents':
            query = params_dict.get('query', '')
            priority = params_dict.get('priority')
            state = params_dict.get('state')
            limit = int(params_dict.get('limit', 10))
            result = search_incidents(query, priority, state, limit)
        
        elif action == 'get_servicenow_kb_article':
            article_id = params_dict.get('article_id', '')
            result = get_kb_article(article_id)
        
        else:
            result = {
                'success': False,
                'error': f"Unknown action: {action}"
            }
        
        # Return in Gateway format
        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': action,
                'apiPath': event.get('apiPath', ''),
                'httpMethod': event.get('httpMethod', 'POST'),
                'httpStatusCode': 200,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps(result)
                    }
                }
            }
        }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': event.get('actionGroup', ''),
                'httpStatusCode': 500,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({
                            'success': False,
                            'error': str(e)
                        })
                    }
                }
            }
        }