from ..LLMInterface import LLMInterface
from ..LLMEnums import OpenRouterEnums
from openrouter import OpenRouter
import logging

class OpenRouterProvider(LLMInterface):

    def __init__(self, api_key:str , default_input_max_characters: int = 1000 , 
                    default_generation_max_output_tokens: int = 1000 ,default_generation_temperature:float = 0.1):

            self.api_key = api_key

            self.default_input_max_characters = default_input_max_characters
            self.default_output_max_characters = default_generation_max_output_tokens
            self.default_generation_temperature = default_generation_temperature

            self.generation_model_id = None

            self.embedding_model_id = None
            self.embedding_size = None

            self.client = OpenRouter(api_key = self.api_key)

            self.enums = OpenRouterEnums
            self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
            self.generation_model_id = model_id

    def set_embedding_model(self, model_id:str , embedding_size: int):
            self.emembedding_model_id = model_id
            self.embedding_size = embedding_size

    def generate_text(self, prompt:str , max_output_tokens:int, temperature:float =None , chat_history:list = []):
                if not self.client:
                    self.logger.error("OpenRouter client was not set")
                    return None
                if not self.generation_model_id:
                    self.logger.error("Generation model id was not set")
                    return None
                max_output_token = max_output_token if max_output_token is not None else self.default_generation_max_output_tokens
                temperature = temperature if temperature is not None else self.default_generation_temperature

                #messages include chat history and the prompt
                response = self.client.chat.send(
                    model = self.generation_model_id,
                    messages = self.process_text(prompt),
                    temperature = temperature,
                    max_tokens = max_output_tokens        
                )

                if not response or not response.text:
                    self.logger.error("Error while generating text with OpenRouter")
                    return None
                return response.text

    def embed_text(self, text:str , document_type: str = None):
          if not self.client:
                self.logger.error("OpenRouter client was not set")
                return None          
          if not self.embedding_model_id:
                self.logger.error("embedding model for OpenRouter is not set")
                return None

          response = self.client.embeddings.generate(input=text, model=self.embedding_model_id)

          if not response or not response.embeddings or not response.embeddings.float:
                self.logger.error("Error while embedding text with cohere")
                return None
          return response

    def construct_prompt(self ,prompt:str , role:str):
        return {
                "role":{role},
                "content":{self.process_text(prompt)},
        }

    ##========================================
    ##Module helper functions
    ##========================================

    def process_text(self , text:str):
            return text.strip()[:self.default_input_max_characters]
    

    