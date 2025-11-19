"""
Example AI analysis module for demonstration
"""


def register_module():
    """
    Register this module with the module registry
    
    Returns:
        Dictionary with module information
    """
    return {
        'name': 'example_analysis',
        'description': 'Example analysis module for demonstration purposes',
        'analyze_function': analyze_data,
        'supported_inputs': ['text', 'numeric'],
        'version': '1.0.0'
    }


def analyze_data(input_data, **kwargs):
    """
    Example analysis function
    
    Args:
        input_data: Input data to analyze
        **kwargs: Additional arguments
        
    Returns:
        Analysis results
    """
    # Simple example analysis
    if isinstance(input_data, str):
        word_count = len(input_data.split())
        char_count = len(input_data)
        return {
            'word_count': word_count,
            'character_count': char_count,
            'analysis_type': 'text'
        }
    elif isinstance(input_data, (int, float)):
        return {
            'value': input_data,
            'squared': input_data ** 2,
            'analysis_type': 'numeric'
        }
    else:
        return {
            'error': 'Unsupported input type',
            'input_type': type(input_data).__name__
        }