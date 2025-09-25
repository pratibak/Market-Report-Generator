# Token tracker for model usage and pricing
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('token_tracker.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

logger.info("Token tracker module initialized")

class TokenTracker:
    def __init__(self):
        logger.info("Initializing token tracker")
        self.data = {
            'openai': {'input': 0, 'output': 0},
            'anthropic': {'input': 0, 'output': 0},
            'gemini': {'input': 0, 'output': 0},
        }
        # Pre-compute pricing constants
        self._openai_input_price = 0.40 / 1_000_000
        self._openai_output_price = 1.60 / 1_000_000
        self._anthropic_input_price = 0.80 / 1_000_000
        self._anthropic_output_price = 4.00 / 1_000_000
        logger.info("Token tracker initialized with pricing constants")

    def add(self, model_group, input_tokens, output_tokens):
        """
        Add token usage for a specific model group.
        
        Use Case:
            Track input and output tokens for different AI models to monitor
            API usage costs and maintain usage statistics for billing purposes.
        
        Args:
            model_group (str): Name of the model group (e.g., 'openai', 'anthropic', 'gemini')
            input_tokens (int): Number of input tokens consumed
            output_tokens (int): Number of output tokens generated
        
        Example:
            >>> tracker.add('openai', 1000, 500)
            >>> summary = tracker.get_summary()
            >>> print(f"OpenAI cost: ${summary['openai_gpt']['price_usd']}")
            OpenAI cost: $0.0008
        """
        logger.debug(f"Adding tokens for {model_group}: input={input_tokens}, output={output_tokens}")
        if model_group in self.data:
            self.data[model_group]['input'] += input_tokens
            self.data[model_group]['output'] += output_tokens
            logger.info(f"Updated {model_group} tokens: total input={self.data[model_group]['input']}, total output={self.data[model_group]['output']}")
        else:
            logger.warning(f"Unknown model group: {model_group}")

    def get_summary(self):
        """
        Generate comprehensive token usage summary with cost calculations.
        
        Use Case:
            Provide detailed overview of AI model usage including token counts
            and estimated costs for budget tracking and usage analysis.
        
        Returns:
            dict: Dictionary containing token counts and costs for each model group
        
        Example:
            >>> summary = tracker.get_summary()
            >>> print(f"Total OpenAI cost: ${summary['openai_gpt']['price_usd']}")
            >>> print(f"Anthropic tokens: {summary['anthropic']['input_tokens']}")
            Total OpenAI cost: $0.0012
            Anthropic tokens: 1500
        """
        logger.info("Generating token usage summary")
        summary = {
            'openai_gpt': {
                'input_tokens': self.data['openai']['input'],
                'output_tokens': self.data['openai']['output'],
                'price_usd': round(
                    self.data['openai']['input'] * self._openai_input_price +
                    self.data['openai']['output'] * self._openai_output_price, 6)
            },
            'anthropic': {
                'input_tokens': self.data['anthropic']['input'],
                'output_tokens': self.data['anthropic']['output'],
                'price_usd': round(
                    self.data['anthropic']['input'] * self._anthropic_input_price +
                    self.data['anthropic']['output'] * self._anthropic_output_price, 6)
            },
            'gemini': {
                'input_tokens': self.data['gemini']['input'],
                'output_tokens': self.data['gemini']['output'],
                'price_usd': 'free'
            }
        }
        logger.info(f"Token summary generated: {summary}")
        return summary

# Singleton instance
tracker = TokenTracker() 