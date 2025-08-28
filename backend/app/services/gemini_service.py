import google.generativeai as genai
from typing import Optional, Dict, List
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        if settings.gemini_api_key:
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            self.is_configured = True
        else:
            self.model = None
            self.is_configured = False
            logger.warning("Gemini API key not configured. AI fallback responses will be disabled.")
    
    def generate_response(self, query: str, context: Optional[str] = None, patient_age: Optional[int] = None) -> Dict[str, any]:
        """Generate AI response using Gemini"""
        if not self.is_configured:
            return {
                'response': "I apologize, but the AI service is currently unavailable. Please try again later or consult with a healthcare professional.",
                'is_fallback': True,
                'error': "AI service not configured"
            }
        
        try:
            # Build the prompt
            prompt = self._build_healthcare_prompt(query, context, patient_age)
            
            # Generate response
            response = self.model.generate_content(prompt)
            
            if response.text:
                return {
                    'response': response.text.strip(),
                    'is_fallback': True,
                    'error': None
                }
            else:
                return {
                    'response': "I'm unable to provide a response at this time. Please consult with a healthcare professional.",
                    'is_fallback': True,
                    'error': "Empty response from AI"
                }
                
        except Exception as e:
            logger.error(f"Error generating Gemini response: {str(e)}")
            return {
                'response': "I'm experiencing technical difficulties. Please try again later or consult with a healthcare professional.",
                'is_fallback': True,
                'error': str(e)
            }
    
    def _build_healthcare_prompt(self, query: str, context: Optional[str] = None, patient_age: Optional[int] = None) -> str:
        """Build a healthcare-focused prompt for Gemini"""
        
        base_prompt = """You are a helpful healthcare information assistant. Your role is to provide general health information and guidance, but you must always emphasize that your responses are for educational purposes only and should not replace professional medical advice.

IMPORTANT GUIDELINES:
1. Always include appropriate medical disclaimers
2. Encourage users to consult healthcare professionals for serious concerns
3. Be empathetic and supportive
4. Provide accurate, evidence-based information when possible
5. If you're unsure about something, say so clearly
6. Never provide specific diagnoses or treatment recommendations
7. Be especially careful with medication advice

"""
        
        if patient_age:
            base_prompt += f"\nPatient age context: {patient_age} years old\n"
        
        if context:
            base_prompt += f"\nRelevant context from medical documents:\n{context}\n"
        
        base_prompt += f"\nUser question: {query}\n"
        base_prompt += "\nPlease provide a helpful, informative response while following the guidelines above:"
        
        return base_prompt
    
    def generate_context_aware_response(self, query: str, relevant_docs: List[Dict[str, any]], patient_age: Optional[int] = None) -> Dict[str, any]:
        """Generate response using relevant document context"""
        if not relevant_docs:
            return self.generate_response(query, patient_age=patient_age)
        
        # Build context from relevant documents
        context_parts = []
        sources = []
        
        for doc in relevant_docs[:3]:  # Use top 3 most relevant documents
            context_parts.append(f"From {doc['source']}: {doc['content'][:500]}...")
            if doc['source'] not in sources:
                sources.append(doc['source'])
        
        context = "\n\n".join(context_parts)
        
        result = self.generate_response(query, context, patient_age)
        result['sources'] = sources
        
        # Only mark as non-fallback if the AI service is actually working
        if not result.get('is_fallback', False):
            result['is_fallback'] = False  # This is context-aware, not pure fallback
        
        return result
    
    def check_service_health(self) -> Dict[str, any]:
        """Check if the Gemini service is healthy"""
        if not self.is_configured:
            return {
                'status': 'unavailable',
                'message': 'API key not configured'
            }
        
        try:
            # Simple test query
            test_response = self.model.generate_content("Hello, are you working?")
            if test_response.text:
                return {
                    'status': 'healthy',
                    'message': 'Service is operational'
                }
            else:
                return {
                    'status': 'error',
                    'message': 'Service returned empty response'
                }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Service error: {str(e)}'
            }