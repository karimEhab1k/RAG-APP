from ..LLMInterface import LLMInterface
from ..LLMEnums import OpenAIEnums
from openai import OpenAI
import logging

class OpenAIProvider(LLMInterface):

    def __init__(self, api_key:str , api_url:str = None , default_input_max_characters: int = 1000 , 
                default_output_max_characters: int = 1000 ,default_generation_tempreature:float = 0.1):

        self.api_key = api_key
        self.api_url = api_url

        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_characters = default_output_max_characters
        self.default_generation_tempreature = default_generation_tempreature

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = OpenAI(
            api_key = self.api_key,
            api_url = self.api_url
        )

        self.enums = OpenAIEnums

        self.logger = logging.getLogger(__name__)


        ##=======================================
        ##FUNCTIONS IMPLEMENTATION FROM INTERFACE
        ##=======================================

        def set_generation_model(self, model_id: str):
            self.generation_model_id = model_id

        def set_embedding_model(self, model_id:str , embedding_size: int):
                self.emembedding_model_id = model_id
                self.embedding_size = embedding_size

        def generate_text(self, prompt:str , max_output_tokens:int, temperature:float =None , chat_history:list = []):
             if not self.client:
                self.logger.error("OpenAI client was not set")
                return None
             if not self.generation_model_id:
                  self.logger.error("Generation model id was not set")
                  return None
             max_output_token = max_output_token if max_output_token is not None else self.default_output_max_characters
             temperature = temperature if temperature is not None else self.default_generation_tempreature

             chat_history.append(
                  self.construct_prompt(prompt=prompt , role= OpenAIEnums.USER.value)
             )
             response = self.client.chat.completions.create(
                  model = self.generation_model_id,
                  messages = chat_history,
                  max_tokens = max_output_tokens,
                  temperature = temperature
             )

             if not response or not response.choices or len(response.choices) == 0 or response.choices[0].message:
                  self.logger.error("Error while generating text with openAI")
             return response.choices[0].message["content"]


        def embed_text(self, text:str , document_type:str = None):
             if not self.client:
                self.logger.error("OpenAI client was not set")
                return None
             if not self.embedding_model_id:
                  self.logger.error("Embedding model was not set")
                  return None
             response = self.client.embeddings.create(
                  model = self.embedding_model_id,
                  input = text,
             )
             if not response or not response.data or len(response.data) == 0 or not response.data[0].embedding:
                  self.logger.error("Error while embedding text with OpenAI")
                  return None
             return response.data[0].embedding
                  
        def construct_prompt(self ,prompt:str , role:str):
            return {
                 "role":role,
                 "content":self.process_text(prompt)
            }
                 
        ##========================================
        ##Module helper functions
        ##========================================

        def process_text(self , text:str):
             return text.strip()[:self.default_input_max_characters]
        