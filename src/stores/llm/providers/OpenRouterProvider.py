from ..LLMInterface import LLMInterface
from ..LLMEnums import OpenRouterEnums
from openrouter import OpenRouter
import logging

class OpenRouterProvider(LLMInterface):

    def __init__(self, api_key:str , default_input_max_characters: int = 10000 , 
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

    def generate_text(self, prompt:dict = {} , max_output_tokens:int=5000, temperature:float =None , chat_history:dict = {}):
                if not self.client:
                    self.logger.error("OpenRouter client was not set")
                    return None
                if not self.generation_model_id:
                    self.logger.error("Generation model id was not set")
                    return None
                max_output_tokens = max_output_tokens if max_output_tokens is not None else self.default_output_max_characters
                temperature = temperature if temperature is not None else self.default_generation_temperature



                # test_message = [
                #       {"role":"system" , "content":"""
                #             You are an assistant to generate a response for the user.,
                #                 You will be provided by a set of docuemnts associated with the user's query.,
                #                 You have to generate a response based on the documents provided.,
                #                 Ignore the documents that are not relevant to the user's query.,
                #                 You can applogize to the user if you are not able to generate a response.,
                #                 You have to generate response in the same language as the user's query.,
                #                 Be polite and respectful to the user.,
                #                 Be precise and concise in your response. Avoid unnecessary information.,
                #             """
                #       },
                #         {"role":"user" , "content":"""
                #             document_numeber1 : When war broke out in the summer of 1914, many Europeans expected it to be short. Some soldiers marched off believing they would be home by Christmas. Instead, the conflict lasted more than four years, drew in countries from every inhabited continent, and killed millions. Known at the time as the Great War, the First World War destroyed empires, redrew maps, and left grievances that would help cause an even deadlier war a generation later.
                #                 The roots of the conflict
                #                 user query: when did the world war 1 start?
                #                 ###answer  
                #             """},
                #      ]
               
                self.messages = []
                self.messages.append(prompt)
                self.messages.append(chat_history)

           
                #messages include chat history and the prompt
                response = self.client.chat.send(
                    model = self.generation_model_id,
                    messages = self.messages,
                    temperature = temperature,
                    max_tokens = max_output_tokens        
                )

                if not response or not response.choices:
                    return None

                message = response.choices[0].message
                if not message or not message.content:
                    return None

                return message.content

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
                "role":role,
                "content":prompt,
        }

    ##========================================
    ##Module helper functions
    ##========================================

    def process_text(self , text:str):
            return text.strip()[:self.default_input_max_characters]
    

    