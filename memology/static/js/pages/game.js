var ws;

var timerTimeout = null;

function getFractionOfTime(timePassed, time) {
    return 1 - timePassed / time;
}

function startTimer(timeStart, time) {
    var progressBar = document.getElementById("progress");
    clearTimeout(timerTimeout);
    var timePassed = (new Date().getTime() - timeStart) / 1000;
    progressBar.style.opacity = 1;
    progressBar.animate(
        [
            { "width": Math.max(0, getFractionOfTime(timePassed, time) * 100) + "%" }, 
            { "width": "0%" }
        ], 
        Math.max(0, time - timePassed) * 1000
    );
    // timerInterval = setInterval(() => {
    //     timePassed = (new Date().getTime() - timeStart) / 1000
    //     document.getElementById("progress").style.width = Math.max(0, getFractionOfTime(timePassed, time) * 100) + '%';
    // }, 500);
    timerTimeout = setTimeout(() => {
        document.getElementById("progress").style.opacity = 0;
    }, Math.max(0, (time * 1000 - new Date().getTime() + timeStart) - 500))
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
            getStateString() {
                let state_strings = [
                    "state_not_started",
                    "state_started",
                    "state_waiting_for_players",
                    "state_players_choose",
                    "state_judge_chooses",
                    "state_round_end",
                    "state_paused",
                    "state_finished"
                ]
                return getLocalizedString(state_strings[this.state])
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
                        startTimer(this.timerStart, this.timerTime)
                        break;
                    case 1:
                        this.state = event.state
                        this.timerStart = event.timer.start
                        this.timerTime = event.timer.time
                        startTimer(this.timerStart, this.timerTime)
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