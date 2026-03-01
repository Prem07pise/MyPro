"""Debug Service for AI-powered code analysis"""

from datetime import datetime
from typing import Optional, Dict, Any, List
import uuid
import json
import boto3
from botocore.exceptions import ClientError

from app.utils.aws_helpers import DynamoDBHelper
from app.config import settings


class BedrockService:
    """Service for Amazon Bedrock AI operations"""
    
    def __init__(self):
        self.use_aws = bool(settings.AWS_ACCESS_KEY_ID)
        
        if self.use_aws:
            self.bedrock_client = boto3.client(
                'bedrock-runtime',
                region_name=settings.AWS_REGION,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
            )
        else:
            self.bedrock_client = None
    
    async def analyze_code(
        self,
        code: str,
        language: str,
        timeout: int = 10
    ) -> Dict[str, Any]:
        """
        Analyze code using Amazon Bedrock
        
        Args:
            code: Code to analyze
            language: Programming language
            timeout: Timeout in seconds (default 10)
        
        Returns:
            Analysis result with error explanation, fix suggestion, improved code, and best practices
        """
        if not self.use_aws or not self.bedrock_client:
            # Mock response for development
            return self._mock_analysis(code, language)
        
        try:
            # Create structured prompt for code analysis
            prompt = f"""You are an expert code reviewer and debugger. Analyze the following {language} code and provide:

1. Error Explanation: Identify any bugs, errors, or issues in the code
2. Fix Suggestion: Explain how to fix the identified issues
3. Improved Code: Provide the corrected version of the code
4. Best Practices: List 3-5 best practices relevant to this code

Code to analyze:
```{language}
{code}
```

Respond in JSON format:
{{
  "error_explanation": "string",
  "fix_suggestion": "string",
  "improved_code": "string",
  "best_practices": ["string", "string", ...]
}}"""

            # Call Bedrock API
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 2000,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3
            }
            
            response = self.bedrock_client.invoke_model(
                modelId=settings.BEDROCK_MODEL_ID,
                body=json.dumps(request_body),
                contentType='application/json',
                accept='application/json'
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            content = response_body.get('content', [])
            
            if content and len(content) > 0:
                text_content = content[0].get('text', '')
                
                # Extract JSON from response
                # Claude might wrap JSON in markdown code blocks
                if '```json' in text_content:
                    json_start = text_content.find('```json') + 7
                    json_end = text_content.find('```', json_start)
                    text_content = text_content[json_start:json_end].strip()
                elif '```' in text_content:
                    json_start = text_content.find('```') + 3
                    json_end = text_content.find('```', json_start)
                    text_content = text_content[json_start:json_end].strip()
                
                analysis = json.loads(text_content)
                
                return {
                    'error_explanation': analysis.get('error_explanation', 'No issues found'),
                    'fix_suggestion': analysis.get('fix_suggestion', 'Code looks good'),
                    'improved_code': analysis.get('improved_code', code),
                    'best_practices': analysis.get('best_practices', [])
                }
            else:
                raise ValueError("Empty response from Bedrock")
                
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            
            raise Exception(f"Bedrock API error ({error_code}): {error_message}")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse Bedrock response: {str(e)}")
        except Exception as e:
            raise Exception(f"Code analysis failed: {str(e)}")
    
    def _mock_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """Mock analysis for development without AWS"""
        return {
            'error_explanation': f"This is a mock analysis for {language} code. In production, this would use Amazon Bedrock to analyze your code for bugs, security issues, and performance problems.",
            'fix_suggestion': "Enable AWS Bedrock integration by setting AWS credentials in your .env file to get real AI-powered code analysis.",
            'improved_code': code,
            'best_practices': [
                "Use descriptive variable names",
                "Add error handling for edge cases",
                "Write unit tests for your functions",
                "Follow language-specific style guides",
                "Add comments for complex logic"
            ]
        }


class DebugService:
    """Service for managing debug sessions and code analysis"""
    
    def __init__(self):
        self.bedrock_service = BedrockService()
        self.use_aws = bool(settings.AWS_ACCESS_KEY_ID)
        
        if self.use_aws:
            self.dynamodb_helper = DynamoDBHelper()
        else:
            # In-memory storage for development
            self.sessions_db = {}
    
    async def analyze_code(
        self,
        project_id: str,
        user_id: str,
        code: str,
        language: str
    ) -> Dict[str, Any]:
        """
        Analyze code and save debug session
        
        Args:
            project_id: Project ID
            user_id: User ID
            code: Code to analyze
            language: Programming language
        
        Returns:
            Analysis result with session ID
        """
        # Validate input
        if not code or not code.strip():
            raise ValueError("Code cannot be empty")
        
        # Analyze code using Bedrock
        analysis = await self.bedrock_service.analyze_code(code, language)
        
        # Create debug session
        session_id = str(uuid.uuid4())
        now = datetime.utcnow()
        
        session_data = {
            'session_id': session_id,
            'project_id': project_id,
            'user_id': user_id,
            'code': code,
            'language': language,
            'analysis': analysis,
            'created_at': now.isoformat(),
            'summary': analysis.get('error_explanation', '')[:200]  # First 200 chars
        }
        
        if self.use_aws:
            # Save to DynamoDB
            await self.dynamodb_helper.put_item(
                settings.DYNAMODB_DEBUG_SESSIONS_TABLE,
                {
                    'sessionId': session_id,
                    'projectId': project_id,
                    'userId': user_id,
                    'code': code,
                    'language': language,
                    'errorExplanation': analysis.get('error_explanation', ''),
                    'fixSuggestion': analysis.get('fix_suggestion', ''),
                    'improvedCode': analysis.get('improved_code', ''),
                    'bestPractices': analysis.get('best_practices', []),
                    'createdAt': now.isoformat(),
                    'summary': session_data['summary']
                }
            )
        else:
            # In-memory storage
            self.sessions_db[session_id] = session_data
        
        return {
            'session_id': session_id,
            'analysis': analysis,
            'created_at': now.isoformat()
        }
    
    async def get_session(
        self,
        session_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get debug session by ID
        
        Args:
            session_id: Session ID
            user_id: User ID for ownership verification
        
        Returns:
            Session data or None
        """
        if self.use_aws:
            # Get from DynamoDB
            session = await self.dynamodb_helper.get_item(
                settings.DYNAMODB_DEBUG_SESSIONS_TABLE,
                {'sessionId': session_id}
            )
            
            if not session:
                return None
            
            # Verify ownership
            if session.get('userId') != user_id:
                raise PermissionError("You don't have permission to access this session")
            
            return {
                'session_id': session.get('sessionId'),
                'project_id': session.get('projectId'),
                'code': session.get('code'),
                'language': session.get('language'),
                'analysis': {
                    'error_explanation': session.get('errorExplanation', ''),
                    'fix_suggestion': session.get('fixSuggestion', ''),
                    'improved_code': session.get('improvedCode', ''),
                    'best_practices': session.get('bestPractices', [])
                },
                'created_at': session.get('createdAt'),
                'summary': session.get('summary', '')
            }
        else:
            # In-memory storage
            session = self.sessions_db.get(session_id)
            
            if not session:
                return None
            
            # Verify ownership
            if session.get('user_id') != user_id:
                raise PermissionError("You don't have permission to access this session")
            
            return session
    
    async def get_project_sessions(
        self,
        project_id: str,
        user_id: str,
        limit: int = 20,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Get debug sessions for a project
        
        Args:
            project_id: Project ID
            user_id: User ID for ownership verification
            limit: Maximum number of sessions to return
            offset: Offset for pagination
        
        Returns:
            List of session summaries with pagination info
        """
        if self.use_aws:
            # Query DynamoDB by project_id
            result = await self.dynamodb_helper.query_items(
                settings.DYNAMODB_DEBUG_SESSIONS_TABLE,
                'projectId = :project_id',
                {':project_id': project_id}
            )
            
            sessions = result.get('items', [])
            
            # Filter by owner
            sessions = [s for s in sessions if s.get('userId') == user_id]
            
            # Sort by created_at descending
            sessions.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
            
            # Apply pagination
            total = len(sessions)
            sessions = sessions[offset:offset + limit]
            
            return {
                'sessions': [
                    {
                        'session_id': s.get('sessionId'),
                        'project_id': s.get('projectId'),
                        'language': s.get('language'),
                        'summary': s.get('summary', ''),
                        'created_at': s.get('createdAt')
                    }
                    for s in sessions
                ],
                'total': total,
                'limit': limit,
                'offset': offset
            }
        else:
            # In-memory storage
            sessions = [
                s for s in self.sessions_db.values()
                if s.get('project_id') == project_id and s.get('user_id') == user_id
            ]
            
            # Sort by created_at descending
            sessions.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            
            # Apply pagination
            total = len(sessions)
            sessions = sessions[offset:offset + limit]
            
            return {
                'sessions': [
                    {
                        'session_id': s.get('session_id'),
                        'project_id': s.get('project_id'),
                        'language': s.get('language'),
                        'summary': s.get('summary', ''),
                        'created_at': s.get('created_at')
                    }
                    for s in sessions
                ],
                'total': total,
                'limit': limit,
                'offset': offset
            }
