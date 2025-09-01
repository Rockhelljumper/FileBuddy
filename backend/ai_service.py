from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import openai
from config import settings
import logging
import json
from sqlalchemy.orm import Session
from database import SessionLocal
from db_service import DatabaseService

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    """Abstract base class for AI providers"""
    
    @abstractmethod
    async def analyze_file(self, content: str, filename: str, file_type: str) -> Dict[str, Any]:
        """Analyze file content and return suggestions"""
        pass
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Return the name of the AI provider"""
        pass

class OpenAIProvider(AIProvider):
    """OpenAI implementation of AI provider"""
    
    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("OpenAI API key is required")
        self.client = openai.AsyncOpenAI(api_key=api_key)
    
    async def analyze_file(self, content: str, filename: str, file_type: str) -> Dict[str, Any]:
        """Analyze file content using OpenAI and return suggestions"""
        try:
            # Truncate content if too long (OpenAI has token limits)
            max_content_length = 8000  # Conservative limit
            if len(content) > max_content_length:
                content = content[:max_content_length] + "... [truncated]"
            
            # Get custom prompts from database
            system_prompt, user_prompt_template = self._get_custom_prompts()
            prompt = self._create_analysis_prompt(content, filename, file_type, user_prompt_template)
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=500
            )
            
            raw_response = response.choices[0].message.content
            logger.info(f"Raw OpenAI response for {filename}: {repr(raw_response)}")
            
            # Clean the response more aggressively
            if raw_response:
                # Strip all leading/trailing whitespace and newlines
                cleaned_response = raw_response.strip()
                logger.info(f"Cleaned OpenAI response for {filename}: {repr(cleaned_response)}")
                
                # Parse the response
                parsed_response = self._parse_response(cleaned_response, filename)
                parsed_response["raw_response"] = raw_response
                
                return parsed_response
            else:
                logger.error(f"Empty response from OpenAI for {filename}")
                raise Exception("Empty response from OpenAI")
            
        except Exception as e:
            logger.error(f"OpenAI analysis failed for {filename}: {e}")
            logger.error(f"Exception type: {type(e)}")
            logger.error(f"Exception args: {e.args}")
            import traceback
            logger.error(f"Full traceback: {traceback.format_exc()}")
            return {
                "suggested_name": filename,
                "suggested_path": "uncategorized",
                "tags": "",
                "summary": f"Analysis failed: {str(e)}",
                "raw_response": f"Error: {str(e)}"
            }
    
    def _create_analysis_prompt(self, content: str, filename: str, file_type: str, template: str = None) -> str:
        """Create a structured prompt for file analysis using custom template"""
        if template is None:
            # Fallback to default template
            template = """Analyze this {file_type} file and provide organization suggestions.

Original filename: {filename}
File type: {file_type}
Content preview:
{content}

Please provide your response in this exact JSON format:
{{
    "suggested_name": "descriptive_filename_with_extension",
    "suggested_path": "category/subcategory",
    "tags": "tag1, tag2, tag3",
    "summary": "Brief description of file content"
}}

Guidelines:
- Use descriptive, professional filenames
- Create logical folder hierarchies (max 3 levels deep)
- Suggest relevant tags for searchability
- Keep summary concise (1-2 sentences)
- Use lowercase with underscores for filenames
- Common categories: documents, reports, invoices, contracts, personal, work, etc."""
        
        # Escape literal braces in template to avoid conflicts with .format()
        # Replace literal JSON braces with double braces for escaping
        escaped_template = template.replace('{', '{{').replace('}', '}}')
        # Then restore our actual placeholders
        escaped_template = escaped_template.replace('{{filename}}', '{filename}')
        escaped_template = escaped_template.replace('{{file_type}}', '{file_type}')  
        escaped_template = escaped_template.replace('{{content}}', '{content}')
        
        return escaped_template.format(
            filename=filename,
            file_type=file_type,
            content=content
        )
    
    def _get_custom_prompts(self) -> tuple[str, str]:
        """Get custom prompts from database settings"""
        try:
            with SessionLocal() as db:
                # Get system prompt
                system_setting = DatabaseService.get_setting(db, "ai_system_prompt")
                system_prompt = system_setting.SettingValue if system_setting else "You are a file organization assistant. Analyze the provided file content and suggest an appropriate filename and folder structure."
                
                # Get user prompt template
                template_setting = DatabaseService.get_setting(db, "ai_user_prompt_template")
                user_template = template_setting.SettingValue if template_setting else None
                
                return system_prompt, user_template
        except Exception as e:
            logger.error(f"Failed to get custom prompts from database: {e}")
            # Return defaults
            return (
                "You are a file organization assistant. Analyze the provided file content and suggest an appropriate filename and folder structure.",
                None
            )
    
    def _parse_response(self, raw_response: str, original_filename: str) -> Dict[str, Any]:
        """Parse AI response and extract structured data"""
        try:
            # Clean the response first
            cleaned_response = raw_response.strip()
            
            # Try to extract JSON from the response
            json_start = cleaned_response.find('{')
            json_end = cleaned_response.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_str = cleaned_response[json_start:json_end]
                logger.info(f"Attempting to parse JSON for {original_filename}: {repr(json_str)}")
                
                try:
                    parsed = json.loads(json_str)
                    logger.info(f"Successfully parsed JSON for {original_filename}")
                    
                    return {
                        "suggested_name": parsed.get("suggested_name", original_filename),
                        "suggested_path": parsed.get("suggested_path", "uncategorized"),
                        "tags": parsed.get("tags", ""),
                        "summary": parsed.get("summary", "")
                    }
                except json.JSONDecodeError as json_err:
                    logger.error(f"JSON decode error for {original_filename}: {json_err}")
                    logger.error(f"Problematic JSON string: {repr(json_str)}")
                    return self._fallback_parse(raw_response, original_filename)
            else:
                logger.warning(f"No JSON braces found in response for {original_filename}")
                logger.warning(f"Full cleaned response: {repr(cleaned_response)}")
                return self._fallback_parse(raw_response, original_filename)
                
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON response for {original_filename}: {e}, using fallback")
            return self._fallback_parse(raw_response, original_filename)
        except Exception as e:
            logger.error(f"Unexpected error parsing response for {original_filename}: {e}")
            return self._fallback_parse(raw_response, original_filename)
    
    def _fallback_parse(self, raw_response: str, original_filename: str) -> Dict[str, Any]:
        """Fallback parsing when JSON parsing fails"""
        lines = raw_response.split('\n')
        
        suggested_name = original_filename
        suggested_path = "uncategorized"
        tags = ""
        summary = ""
        
        for line in lines:
            line = line.strip()
            if 'filename' in line.lower() or 'name' in line.lower():
                # Extract filename suggestion
                parts = line.split(':')
                if len(parts) > 1:
                    suggested_name = parts[1].strip().strip('"')
            elif 'folder' in line.lower() or 'path' in line.lower() or 'category' in line.lower():
                # Extract path suggestion
                parts = line.split(':')
                if len(parts) > 1:
                    suggested_path = parts[1].strip().strip('"')
            elif 'tag' in line.lower():
                # Extract tags
                parts = line.split(':')
                if len(parts) > 1:
                    tags = parts[1].strip().strip('"')
            elif 'summary' in line.lower() or 'description' in line.lower():
                # Extract summary
                parts = line.split(':')
                if len(parts) > 1:
                    summary = parts[1].strip().strip('"')
        
        return {
            "suggested_name": suggested_name or original_filename,
            "suggested_path": suggested_path or "uncategorized",
            "tags": tags,
            "summary": summary or "AI analysis completed"
        }
    
    def get_provider_name(self) -> str:
        return "openai"

class AIService:
    """Main AI service that manages different providers"""
    
    def __init__(self):
        self.providers = {}
        self.current_provider = None
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize available AI providers"""
        try:
            if settings.openai_api_key:
                self.providers["openai"] = OpenAIProvider(settings.openai_api_key)
                self.current_provider = "openai"
                logger.info("OpenAI provider initialized")
        except Exception as e:
            logger.error(f"Failed to initialize AI providers: {e}")
    
    async def analyze_file(self, content: str, filename: str, file_type: str) -> Dict[str, Any]:
        """Analyze file using the current AI provider"""
        if not self.current_provider or self.current_provider not in self.providers:
            raise ValueError("No AI provider available")
        
        provider = self.providers[self.current_provider]
        return await provider.analyze_file(content, filename, file_type)
    
    def set_provider(self, provider_name: str) -> bool:
        """Set the current AI provider"""
        if provider_name in self.providers:
            self.current_provider = provider_name
            logger.info(f"AI provider set to: {provider_name}")
            return True
        return False
    
    def get_current_provider(self) -> Optional[str]:
        """Get the current AI provider name"""
        return self.current_provider
    
    def get_available_providers(self) -> List[str]:
        """Get list of available AI providers"""
        return list(self.providers.keys())

# Global AI service instance
ai_service = AIService()
