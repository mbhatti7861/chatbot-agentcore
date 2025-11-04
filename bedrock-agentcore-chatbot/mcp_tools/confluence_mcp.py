"""
Confluence MCP Tool - Lambda Function for AgentCore Gateway

This Lambda function implements MCP tool endpoints for Confluence read-only access.
Deployed as a Lambda target for AgentCore Gateway.
"""

import json
import os
import boto3
import requests
from typing import Dict, Any

# AWS clients
secrets_manager = boto3.client('secretsmanager')


def get_credentials() -> Dict[str, str]:
    """Retrieve Confluence API credentials from Secrets Manager."""
    secret_name = os.environ['CONFLUENCE_SECRET_NAME']
    response = secrets_manager.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])


def search_confluence(query: str, limit: int = 5) -> Dict[str, Any]:
    """
    Search Confluence for pages matching the query.
    
    Args:
        query: Search keywords
        limit: Maximum results
    
    Returns:
        MCP-formatted response with search results
    """
    try:
        creds = get_credentials()
        base_url = os.environ['CONFLUENCE_BASE_URL']
        
        headers = {
            'Authorization': f"Bearer {creds['api_token']}",
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Confluence CQL search
        endpoint = f"{base_url}/rest/api/content/search"
        params = {
            'cql': f'text ~ "{query}" AND type=page',
            'limit': limit,
            'expand': 'space,history.lastUpdated'
        }
        
        response = requests.get(endpoint, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get('results', []):
            results.append({
                'id': item['id'],
                'title': item['title'],
                'space': item.get('space', {}).get('name', 'Unknown'),
                'url': f"{base_url}/wiki{item['_links']['webui']}",
                'last_updated': item.get('history', {}).get('lastUpdated', {}).get('when', '')
            })
        
        return {
            'success': True,
            'results': results,
            'count': len(results),
            'query': query
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def get_confluence_page(page_id: str) -> Dict[str, Any]:
    """
    Retrieve full Confluence page content.
    
    Args:
        page_id: Confluence page ID
    
    Returns:
        MCP-formatted response with page content
    """
    try:
        creds = get_credentials()
        base_url = os.environ['CONFLUENCE_BASE_URL']
        
        headers = {
            'Authorization': f"Bearer {creds['api_token']}",
            'Content-Type': 'application/json'
        }
        
        endpoint = f"{base_url}/rest/api/content/{page_id}"
        params = {'expand': 'body.storage,space,version'}
        
        response = requests.get(endpoint, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        page = response.json()
        
        # Clean HTML content
        import re
        content = page.get('body', {}).get('storage', {}).get('value', '')
        content_clean = re.sub('<[^<]+?>', '', content)
        content_clean = re.sub(r'\s+', ' ', content_clean).strip()
        
        return {
            'success': True,
            'page': {
                'id': page['id'],
                'title': page['title'],
                'space': page.get('space', {}).get('name', ''),
                'content': content_clean[:5000],  # Limit content length
                'url': f"{base_url}/wiki{page['_links']['webui']}",
                'version': page.get('version', {}).get('number', 0)
            }
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler for Confluence MCP tool.
    Receives requests from AgentCore Gateway and routes to appropriate function.
    
    Args:
        event: Gateway invocation event with action and parameters
        context: Lambda context
    
    Returns:
        MCP tool response
    """
    print(f"Received event: {json.dumps(event)}")
    
    try:
        # Extract action from event
        # AgentCore Gateway sends action in 'actionGroup' field
        action = event.get('actionGroup', event.get('function', ''))
        
        # Extract parameters
        parameters = event.get('parameters', [])
        params_dict = {}
        
        if isinstance(parameters, list):
            for param in parameters:
                params_dict[param['name']] = param['value']
        else:
            params_dict = parameters
        
        # Route to appropriate function
        if action == 'search_confluence':
            query = params_dict.get('query', '')
            limit = int(params_dict.get('limit', 5))
            result = search_confluence(query, limit)
        
        elif action == 'get_confluence_page':
            page_id = params_dict.get('page_id', '')
            result = get_confluence_page(page_id)
        
        else:
            result = {
                'success': False,
                'error': f"Unknown action: {action}"
            }
        
        # Return in Gateway-expected format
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