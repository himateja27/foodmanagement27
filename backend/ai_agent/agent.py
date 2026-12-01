import logging

from django.conf import settings
from google import genai
from google.genai import types

from .prompts import SYSTEM_PROMPT
from .tools import AITools
from .vector_store import semantic_food_search

logger = logging.getLogger(__name__)

TOOL_SCHEMAS = [
    ('search_food', 'Search available menu records by name and filters.', {'food_name': 'string', 'category': 'string', 'food_type': 'string', 'max_price': 'number', 'minimum_rating': 'number'}, []),
    ('recommend_food', 'Recommend available dishes from the database using preferences, budget and diet.', {'preferences': 'string', 'budget': 'number', 'food_type': 'string', 'category': 'string', 'minimum_rating': 'number'}, []),
    ('get_food_details', 'Retrieve ingredients and complete details for one food ID.', {'food_id': 'integer'}, ['food_id']),
    ('add_to_cart', 'Prepare an add-to-cart action for explicit user confirmation. This tool never mutates the cart.', {'food_id': 'integer', 'quantity': 'integer'}, ['food_id']),
    ('get_cart_summary', 'Retrieve the authenticated user current cart and totals.', {}, []),
    ('get_order_status', 'Retrieve one authenticated order status, or the latest order when omitted.', {'order_id': 'integer'}, []),
    ('get_order_history', 'Retrieve the authenticated user previous orders.', {}, []),
]


class GeminiConfigurationError(Exception):
    pass


class GeminiServiceError(Exception):
    pass


class FoodHubAgent:
    def __init__(self, user):
        self.client = None
        self.tools = AITools(user)

    def declarations(self):
        declarations = []
        for name, description, fields, required in TOOL_SCHEMAS:
            properties = {key: {'type': value} for key, value in fields.items()}
            declarations.append(types.FunctionDeclaration(name=name, description=description, parameters_json_schema={'type': 'object', 'properties': properties, 'required': required, 'additionalProperties': False}))
        return [types.Tool(function_declarations=declarations)]

    def execute_tool(self, call):
        allowed = {'search_food', 'recommend_food', 'get_food_details', 'add_to_cart', 'get_cart_summary', 'get_order_status', 'get_order_history'}
        if call.name not in allowed:
            return {'error': 'Unsupported tool.'}
        method = getattr(self.tools, call.name)
        args = {key: value for key, value in (call.args or {}).items() if key != 'user_id'}
        try:
            return method(**args)
        except TypeError:
            return {'error': 'Tool arguments were invalid.'}

    def run(self, message, history):
        if not settings.GEMINI_API_KEY:
            raise GeminiConfigurationError('GEMINI_API_KEY is not configured on the Django server.')
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY, http_options=types.HttpOptions(timeout=30000))
        contents = [types.Content(role='user' if role == 'USER' else 'model', parts=[types.Part.from_text(text=content)]) for role, content in history[-12:]]
        retrieved = semantic_food_search(message, limit=5)
        context = '\n'.join(f"- {food.name}: ₹{food.price}, rating {food.rating}, {food.food_type}, ID {food.id}" for food in retrieved)
        contents.append(types.Content(role='user', parts=[types.Part.from_text(text=f'Retrieved menu context:\n{context}\n\nCustomer message: {message}')]))
        recommendations = []
        pending_action = {}
        for _ in range(4):
            try:
                response = self.client.models.generate_content(model=settings.GEMINI_MODEL, contents=contents, config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, tools=self.declarations(), automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True), temperature=0.3, max_output_tokens=700))
            except Exception as exc:
                logger.exception('Gemini generation failed', extra={'gemini_error_type': type(exc).__name__, 'gemini_error_code': getattr(exc, 'code', None)})
                raise GeminiServiceError('FoodHub AI is temporarily unavailable. Please try again shortly.') from exc
            calls = response.function_calls or []
            if not calls:
                return {'message': response.text or 'I could not produce a response. Please try again.', 'recommendations': recommendations, 'pending_action': pending_action}
            contents.append(response.candidates[0].content)
            responses = []
            for call in calls:
                result = self.execute_tool(call)
                if isinstance(result, list):
                    recommendations.extend(result)
                elif isinstance(result, dict) and result.get('confirmation_required'):
                    pending_action = {**result['action'], 'food': result.get('food')}
                responses.append(types.Part.from_function_response(name=call.name, response={'result': result}))
            contents.append(types.Content(role='tool', parts=responses))
        return {'message': 'I reached the safe tool limit. Please narrow the request.', 'recommendations': recommendations, 'pending_action': pending_action}
