var ws;
const uuid = "{{ user.uuid }}";
const lobby_name = "{{ user.lobby }}"
var pack_id = +"{{ game.pack_id }}"
var timer = null

function getFractionOfTime(timePassed, time) {
    return 1 - timePassed / time;
}

function startTimer(timeStart, time) {
    clearInterval(timer);
    timePassed = 0;
    document.getElementById("progress").style.transitionDuration = "0s"
    document.getElementById("progress").style.width = "100%"
    document.getElementById("progress").style.transitionDuration = null
    timer = setInterval(() => {
        timePassed = (new Date().getTime() / 1000 - timeStart)
        document.getElementById("progress").style.width = Math.max(0, getFractionOfTime(timePassed, time) * 100) + '%';
    }, 1000);
    setTimeout(() => { clearInterval(timer); }, time)
}

document.addEventListener("alpine:init", () => {
    Alpine.data("gameData", () => {
        return {
            state: 0,
            eventId: 0,
            timerStart: 0,
            timerTime: 0,
            canChoose: false,
            showTable: false,
            memes: [],
            texts: [],
            hand: [],
            chooseCard(id) {
                ws.send(JSON.stringify({
                    answer: {
                        event_id: this.eventId,
                        card_id: id
                    }
                }))
            },
            processEvent(event) {
                this.eventId = event.id
                switch (event.type) {
                    case 0:
                        gameData = event.game_data
                        this.state = gameData.state
                        this.texts = gameData.table
                        this.memes = [gameData.meme].filter(n => n)
                        this.hand = gameData.hand
                        this.timerStart = gameData.timer.start
                        this.timerTime = gameData.timer.time
                        break;
                    case 1:
                        this.state = event.state
                        this.timerStart = event.timer.start
                        this.timerTime = event.timer.time
                        break;
                    case 2:
                        this.hand = event.hand
                        break;
                    case 3:
                        this.memes = [event.meme].filter(n => n)
                        break;
                    case 4:
                        this.canChoose = true
                        break;
                    case 5:
                        while (this.texts.length < event.cnt) {
                            this.texts.push({
                                text: "ты че читаешь тебе нельзя читать это"
                            })
                        }
                        break;
                    case 6:
                        this.showTable = true;
                        this.texts = event.cards
                        break;
                    case 7:
                        this.memes = [event.meme].filter(n => n)
                        this.texts = [event.card].filter(n => n)
                        this.winner = event.user
                        break;
                }
            },
            init() {
                ws = new WebSocket(`ws://${window.location.host}/ws/game`);
                ws.onmessage = (event) => {
                    console.log(event.data)
                    this.processEvent(JSON.parse(event.data).event)
                }
            },
        }
    })
})
async function leaveGame() {
    await API.kickPlayer(lobby_name, uuid)
    document.location.reload()
}
async function startGame() {
    await API.startGame(lobby_name)
}