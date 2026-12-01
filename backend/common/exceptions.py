from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        if isinstance(response.data, list):
            response.data = {'detail': response.data}
        elif isinstance(response.data, dict) and 'detail' in response.data:
            response.data['detail'] = str(response.data['detail'])
    return response
