
from .BaseController import BaseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader
from langchain_docling.loader import DoclingLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


class ProcessController(BaseController):
    TEXT_EXTENSIONS = {".txt", ".md"}
    DOCLING_EXTENSIONS = {".pdf", ".docx", ".pptx"}

    def __init__(self, project_id: str):
        super().__init__()
        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id=project_id)

    def get_file_extension(self, file_id: str) -> str:
        return os.path.splitext(file_id)[-1].lower()

    def get_loader(self, file_path: str):
        ext = self.get_file_extension(file_path)

        if ext in self.TEXT_EXTENSIONS:
            return TextLoader(file_path, encoding="utf-8-sig")

        if ext in self.DOCLING_EXTENSIONS:
            return DoclingLoader(file_path=file_path)

        return None  # unsupported type

    def get_file_content(self, file_id: str):
        file_path = os.path.join(self.project_path, file_id)

        if not os.path.exists(file_path):
            return None

        loader = self.get_loader(file_path)
        if loader is None:
            return None

        try:
            return loader.load()
        except RuntimeError as e:
            # Only retry text files that failed because of their encoding
            if not isinstance(e.__cause__, UnicodeDecodeError):
                raise
            return TextLoader(file_path, encoding="cp1252").load()

    def process_file_content(self, file_docs: list , file_id:str , chunk_size:int=100 , overlap_size:int=20):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size = chunk_size,
            chunk_overlap = overlap_size,
            length_function = len,
        )

        text_content = [doc.page_content for doc in file_docs]
        meta_content = [doc.metadata for doc in file_docs]

        chunks = text_splitter.create_documents(text_content , metadatas = meta_content)

        return chunks