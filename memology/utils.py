from memology.types.pack import Card, Pack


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
    12: "You are in another lobby",
    13: "You are already in that lobby",
}

def create_pack(name):
    cards1 = [Card(i, "/", None) for i in range(5)]
    cards2 = [Card(i, None, "as") for i in range(5, 10)]
    return Pack(name, cards1, cards2)

def get_error(error_code):
    return {"error_code": error_code, "error_text": error[error_code]}
