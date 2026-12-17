from ..LLMInterface import LLMInterface
from openrouter import OpenRouter
import logging

class NvidiaProvider(LLMInterface):

    def __init__(self, api_key:str , default_input_max_characters: int = 1000 , 
                    default_output_max_characters: int = 1000 ,default_generation_tempreature:float = 0.1):

            self.api_key = api_key

            self.default_input_max_characters = default_input_max_characters
            self.default_output_max_characters = default_output_max_characters
            self.default_generation_tempreature = default_generation_tempreature

            self.generation_model_id = None

            self.embedding_model_id = None
            self.embedding_size = None

            self.client = OpenRouter(api_key = self.api_key)

            self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
            self.generation_model_id = model_id

    def set_embedding_model(self, model_id:str , embedding_size: int):
            self.emembedding_model_id = model_id
            self.embedding_size = embedding_size

    