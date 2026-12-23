from enum import Enum

class ResponseSignal(Enum):
    FILE_EXCEEDED_LIMIT = "The file size exceeded the limit."
    FILE_TYPE_NOT_SUPPORTED =  "The file type you uploaded is no supported."
    VALIDATION_SUCCESS = "The file Validated successfully."
    UPLOAD_SUCCESS = "The file uploaded successfully."
    PROCESSING_SUCCESS = "processing_success"
    PROCESSING_FAILED = "processing_failed"
    NO_FILES_ERRORS = "no_files_found"
    FILE_ID_ERROR = "no_file_found_with_this_id"
    PROJECT_NOT_FOUND_ERROR = "project_not_found"
    INSERT_INTO_VECTORDB_ERROR = "insertion_error"
    INSERT_INTO_VECTORDB_SUCCESS = "insertion_succeeded"
    VECTORDB_COLLECTION_RETRIEVED = "vector_db_collection_retrieved_successfully"
    VECTORDB_SEARCH_ERROR = "vectordb_search_error"
    VECTORDB_SEARCH_SUCCESS = "vectordb_search_error" 
    RAG_ANSWER_ERROR = "rag_answer_error"
    RAG_ANSWER_SUCCESS = "rag_answer_success"