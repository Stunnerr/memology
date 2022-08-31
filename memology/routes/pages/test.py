
from fastapi import APIRouter
from fastapi.responses import HTMLResponse


router = APIRouter(
    tags=["page"]
)

html = """
<!DOCTYPE html>
<html>
    <head>
        <title>Chat</title>
        <script defer>
        function evlist(event) {
            event.preventDefault();
            const username = document.getElementById("username").value
            const password = document.getElementById("password").value
            auth_join(username, password);
            return false;
        }
        async function auth_join(username, password) {
            const auth = await fetch('/api/v0/auth/login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username:username, password:password})
            });
            const authout = await auth.text();
            console.log(authout);

            const create = await fetch('/api/v0/games/niger', {
                method: 'POST'
            });
            const createout = await create.json();
            console.log(createout);

            const joing = await fetch('/api/v0/games/niger/join', {
                method: 'POST'
            });
            const joinout = await joing.json();
            console.log(joinout);
        }
        </script>
    </head>
    <body>
        <h1>WebSocket Chat</h1>
        <h2 id="error-box" style="color:red;">Not connected</h2>
        <form action="" onsubmit="return connect(event);">
            <button type="submit" id="recon-btn">Reconnect</button>
        </form>
        <h2>Your ID: <span id="ws-id"></span></h2>
        <form action="" onsubmit="return evlist(event);">
            <input type="text" id="username" placeholder="имя"/>
            <input type="text" id="password" autocomplete="off"/>
            <button type="submit">login</button>
        </form>
        <form action="" onsubmit="return sendMessage(event);">
            <input type="text" id="messageText" autocomplete="off"/>
            <button type="submit">Send</button>
        </form>
        <ul id='messages'>
        </ul>
        <script>
            var ws;
            function connect(event) {
                event.preventDefault();
                var errbox = document.getElementById('error-box')
                errbox.innerText = ""
                document.getElementById("recon-btn").disabled = true;
                var client_id = Date.now()
                document.querySelector("#ws-id").textContent = client_id;
                ws = new WebSocket(`ws://${window.location.host}/ws/game`);
                ws.onmessage = function(event) {
                    var messages = document.getElementById('messages')
                    var message = document.createElement('li')
                    var content = document.createTextNode(event.data)
                    message.appendChild(content)
                    messages.appendChild(message)
                };
                ws.onclose = function(event) {
                    var errbox = document.getElementById('error-box')
                    errbox.innerText = "Disconnected"
                    document.getElementById("recon-btn").disabled = false;
                };
                return false;
            }
            function sendMessage(event) {
                event.preventDefault()
                var input = document.getElementById("messageText")
                ws.send(input.value)
                return false;
            }
        </script>
    </body>
</html>
"""


@router.get("/testpage")
async def game():
    return HTMLResponse(html)