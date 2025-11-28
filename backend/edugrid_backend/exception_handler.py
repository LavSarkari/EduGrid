from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF that standardizes error responses.
    All errors will be returned in the format: {"detail": "error message"}
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Standardize the error response format
        custom_response_data = {}
        
        if isinstance(response.data, dict):
            # If there's a 'detail' key, use it
            if 'detail' in response.data:
                custom_response_data['detail'] = response.data['detail']
            # If there's a 'non_field_errors' key, use the first error
            elif 'non_field_errors' in response.data:
                errors = response.data['non_field_errors']
                custom_response_data['detail'] = errors[0] if isinstance(errors, list) else str(errors)
            # Otherwise, combine all field errors
            else:
                error_messages = []
                for field, errors in response.data.items():
                    if isinstance(errors, list):
                        error_messages.append(f"{field}: {errors[0]}")
                    else:
                        error_messages.append(f"{field}: {str(errors)}")
                custom_response_data['detail'] = '; '.join(error_messages)
        elif isinstance(response.data, list):
            # If response.data is a list, take the first item
            custom_response_data['detail'] = response.data[0] if response.data else 'An error occurred'
        else:
            # Fallback for other types
            custom_response_data['detail'] = str(response.data)
        
        response.data = custom_response_data

    return response 
