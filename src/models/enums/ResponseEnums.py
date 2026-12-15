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