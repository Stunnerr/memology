from memology.types.pack import Card, Pack
from fastapi import status

error = {
    1: (status.HTTP_404_NOT_FOUND, "Invalid username or password"),
    2: (status.HTTP_401_UNAUTHORIZED, "No token provided"),
    3: (status.HTTP_401_UNAUTHORIZED, "Invalid token"),
    4: (status.HTTP_401_UNAUTHORIZED, "Token has expired"),
    5: (status.HTTP_403_FORBIDDEN, "Must be real user"),
    6: (status.HTTP_401_UNAUTHORIZED, "Already logged in"),
    7: (status.HTTP_409_CONFLICT, "User with that name exists"),
    8: (status.HTTP_403_FORBIDDEN, "Access denied"),
    9: (status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal error"),
    10: (status.HTTP_404_NOT_FOUND, "Lobby not found"),
    11: (status.HTTP_409_CONFLICT, "Lobby with that name already exists"),
    12: (status.HTTP_409_CONFLICT, "You are in another lobby"),
    13: (status.HTTP_403_FORBIDDEN, "You are already in that lobby"),
    14: (status.HTTP_403_FORBIDDEN, "You are not in lobby"),
    15: (status.HTTP_403_FORBIDDEN, "Invalid lobby password"),
    16: (status.HTTP_403_FORBIDDEN, "Lobby is full"),
    17: (status.HTTP_403_FORBIDDEN, "You are not admin"),
    20: (status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Invalid file type provided"),
    30: (status.HTTP_400_BAD_REQUEST, "Passwords do not match"),
    31: (status.HTTP_400_BAD_REQUEST, "New password is equal to old password")
}


def load_pack(pid: int, state):
    if pid in state.packs:
        return state.packs[pid]
    pack = init_pack(pid)
    state.packs[pid] = pack
    return pack


def init_pack(pid: int):
    cards1 = [Card(id=i, path="/") for i in range(5)]
    cards2 = [Card(id=i, text="as") for i in range(5, 10)]
    return Pack("1", cards1, cards2)


def get_error(error_code):
    return error[error_code]
