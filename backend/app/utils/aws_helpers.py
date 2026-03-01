"""AWS Helper utilities for Cognito, DynamoDB, and S3"""

import boto3
from botocore.exceptions import ClientError
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import json
import uuid

from app.config import settings


class CognitoHelper:
    """Helper class for AWS Cognito operations"""
    
    def __init__(self):
        self.client = boto3.client(
            'cognito-idp',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
        self.user_pool_id = settings.COGNITO_USER_POOL_ID
        self.client_id = settings.COGNITO_CLIENT_ID
    
    async def signup(self, email: str, password: str) -> Dict[str, Any]:
        """Sign up a new user"""
        try:
            response = self.client.sign_up(
                ClientId=self.client_id,
                Username=email,
                Password=password,
                UserAttributes=[
                    {'Name': 'email', 'Value': email}
                ]
            )
            return {
                'user_sub': response['UserSub'],
                'user_confirmed': response.get('UserConfirmed', False)
            }
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'UsernameExistsException':
                raise ValueError('User already exists')
            elif error_code == 'InvalidPasswordException':
                raise ValueError('Password does not meet requirements')
            else:
                raise Exception(f'Cognito error: {str(e)}')
    
    async def login(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate user and get tokens"""
        try:
            response = self.client.initiate_auth(
                ClientId=self.client_id,
                AuthFlow='USER_PASSWORD_AUTH',
                AuthParameters={
                    'USERNAME': email,
                    'PASSWORD': password
                }
            )
            
            auth_result = response['AuthenticationResult']
            return {
                'access_token': auth_result['AccessToken'],
                'id_token': auth_result['IdToken'],
                'refresh_token': auth_result['RefreshToken'],
                'expires_in': auth_result['ExpiresIn']
            }
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NotAuthorizedException':
                raise ValueError('Invalid email or password')
            elif error_code == 'UserNotFoundException':
                raise ValueError('User not found')
            else:
                raise Exception(f'Cognito error: {str(e)}')
    
    async def verify_token(self, access_token: str) -> Dict[str, Any]:
        """Verify access token and get user info"""
        try:
            response = self.client.get_user(AccessToken=access_token)
            
            user_attributes = {attr['Name']: attr['Value'] for attr in response['UserAttributes']}
            return {
                'username': response['Username'],
                'email': user_attributes.get('email'),
                'user_sub': user_attributes.get('sub')
            }
        except ClientError as e:
            raise ValueError('Invalid or expired token')
    
    async def logout(self, access_token: str) -> None:
        """Sign out user (invalidate token)"""
        try:
            self.client.global_sign_out(AccessToken=access_token)
        except ClientError as e:
            # Token might already be invalid, which is fine
            pass


class DynamoDBHelper:
    """Helper class for DynamoDB operations"""
    
    def __init__(self):
        self.dynamodb = boto3.resource(
            'dynamodb',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
    
    def get_table(self, table_name: str):
        """Get DynamoDB table"""
        return self.dynamodb.Table(table_name)
    
    async def put_item(self, table_name: str, item: Dict[str, Any]) -> None:
        """Put item in DynamoDB table"""
        table = self.get_table(table_name)
        table.put_item(Item=item)
    
    async def get_item(self, table_name: str, key: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get item from DynamoDB table"""
        table = self.get_table(table_name)
        response = table.get_item(Key=key)
        return response.get('Item')
    
    async def query_items(
        self, 
        table_name: str, 
        key_condition_expression: str,
        expression_attribute_values: Dict[str, Any],
        limit: int = 20,
        exclusive_start_key: Optional[Dict[str, Any]] = None,
        index_name: Optional[str] = None,
        scan_index_forward: bool = False
    ) -> Dict[str, Any]:
        """Query items from DynamoDB table"""
        table = self.get_table(table_name)
        
        kwargs = {
            'KeyConditionExpression': key_condition_expression,
            'ExpressionAttributeValues': expression_attribute_values,
            'Limit': limit,
            'ScanIndexForward': scan_index_forward
        }
        
        if exclusive_start_key:
            kwargs['ExclusiveStartKey'] = exclusive_start_key
        
        if index_name:
            kwargs['IndexName'] = index_name
        
        response = table.query(**kwargs)
        return {
            'items': response.get('Items', []),
            'last_evaluated_key': response.get('LastEvaluatedKey')
        }
    
    async def update_item(
        self, 
        table_name: str, 
        key: Dict[str, Any],
        update_expression: str,
        expression_attribute_values: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update item in DynamoDB table"""
        table = self.get_table(table_name)
        response = table.update_item(
            Key=key,
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_attribute_values,
            ReturnValues='ALL_NEW'
        )
        return response.get('Attributes')
    
    async def delete_item(self, table_name: str, key: Dict[str, Any]) -> None:
        """Delete item from DynamoDB table"""
        table = self.get_table(table_name)
        table.delete_item(Key=key)


class S3Helper:
    """Helper class for S3 operations"""
    
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
        self.bucket_name = settings.S3_STORAGE_BUCKET
    
    async def upload_json(self, key: str, data: Dict[str, Any]) -> str:
        """Upload JSON data to S3"""
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=json.dumps(data),
                ContentType='application/json',
                ServerSideEncryption='AES256'
            )
            return key
        except ClientError as e:
            raise Exception(f'S3 upload error: {str(e)}')
    
    async def download_json(self, key: str) -> Dict[str, Any]:
        """Download JSON data from S3"""
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=key
            )
            data = json.loads(response['Body'].read())
            return data
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                raise ValueError('File not found')
            raise Exception(f'S3 download error: {str(e)}')
    
    async def generate_presigned_url(self, key: str, expiration: int = 3600) -> str:
        """Generate presigned URL for S3 object (1 hour expiration)"""
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': key
                },
                ExpiresIn=expiration
            )
            return url
        except ClientError as e:
            raise Exception(f'S3 presigned URL error: {str(e)}')
    
    async def delete_object(self, key: str) -> None:
        """Delete object from S3"""
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
        except ClientError as e:
            raise Exception(f'S3 delete error: {str(e)}')
    
    async def upload_file(self, key: str, file_path: str) -> str:
        """Upload file to S3"""
        try:
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                key,
                ExtraArgs={'ServerSideEncryption': 'AES256'}
            )
            return key
        except ClientError as e:
            raise Exception(f'S3 upload error: {str(e)}')
