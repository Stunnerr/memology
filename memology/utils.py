from memology.types.pack import Card, Pack


error = {
    1: (404, "Invalid username or password"),
    2: (401, "No token provided"),
    3: (401, "Invalid token"),
    4: (401, "Token has expired"),
    5: (403, "Must be real user"),
    6: (401, "Already logged in"),
    7: (409, "User with that name exists"),
    8: (403, "Access denied"),
    9: (500, "Internal error"),
    10: (404, "Game not found"),
    11: (409, "Game with that name already exists"),
    12: (409, "You are in another lobby"),
    13: (403, "You are already in that lobby"),
    14: (403, "You are not in lobby"),
    20: (403, "Invalid file type provided"),
}

def init_pack(pid: int):
    cards1 = [Card(id=i, path="/") for i in range(5)]
    cards2 = [Card(id=i, text="as") for i in range(5, 10)]
    return Pack("1", cards1, cards2)

def get_error(error_code):
    return error[error_code]
