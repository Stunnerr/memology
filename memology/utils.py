error = {
    1: "No token provided",
    2: "Invalid token",
    3: "Token has expired",
    4: "Must be authorized",
    10: "Game not found",
    10: "Game with that name already exists",
}

def get_error(error_code):
    return {"error_code": error_code, "error_text": error[error_code]}