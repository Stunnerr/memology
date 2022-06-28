import re

error = {
    1: "No username",
    2: "Invalid username or password",
    3: "No token provided",
    4: "Invalid token",
    5: "Token has expired",
    6: "Must be real user",
    7: "Already logged in",
    8: "User with that name exists",
    10: "Game not found",
    11: "Game with that name already exists",
}

def get_error(error_code):
    return {"error_code": error_code, "error_text": error[error_code]}

def clear_field (field):
    return re.sub("[^a-zA-Z0-9_.а-яА-Я]", '', field)