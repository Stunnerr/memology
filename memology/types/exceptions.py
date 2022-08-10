class APIException(BaseException):
    error_id: int

    def __init__(self, error_id: int):
        self.error_id = error_id
