async function getGame(name) {
    const game = await API.getGame(name)
    return {
        name: game.name,
        players: game.players,
        mode: game.mode,
        state: game.state,
    }
}
async function joinGame(name, password) {
    json = await API.joinGame(name, password)
    if (json.response == 1) {
        document.location.reload()
    }
}
async function createGame(data) {
    json = await API.createGame(data.name, data.pid, data.maxplayers, data.password)
    if (json.response == 1) {
        window.dispatchEvent(new CustomEvent("refresh-list"));
    }
}
document.addEventListener("alpine:init", () => {
    Alpine.data("gameListData", () => {
        return {
            gameList: [],
            chosen: '',
            canRefresh: true,
            init() {
                API.getGames().then((games) => {
                    this.gameList = games
                })
                this.interval = setInterval(() => {
                    API.getGames().then((games) => {
                        this.gameList = games
                    })
                }, 5000)
            },
            refresh() {
                if (!this.canRefresh) return;
                this.canRefresh = false
                setTimeout(() => {
                    this.canRefresh = true
                }, 1000)
                clearInterval(this.interval)
                API.getGames().then((games) => {
                    this.gameList = games
                })
            },

        }
    })
    Alpine.data("createData", () => {
        return {
            show: false,
            name: '',
            pid: 0,
            packname: 'Выберите пак',
            maxplayers: 6,
            password: '',
            canCreate() {
                return this.pid > 0 && this.name.length > 0;
            },
            maxPlayers() {
                let cnt = this.maxplayers;
                let s = `${cnt} игроков`;
            }
        }
    })
    Alpine.data("packSelectData", () => {
        return {
            show: false,
            packsView: [],
            packs: [],
            count: 10,
            offset: 0,
            query: "",
            field: "games asc",
            toggle() {
                if (this.show) {
                    this.show = false;
                    this.packs = [...this.packsView];
                    this.packsView = [];
                } else {
                    this.show = true;
                    if (this.packs.length) {
                        this.packsView = [...this.packs];
                        this.packs = [];
                    } else {
                        this.search()
                    }
                }
            },
            async load() {
                let [field, order] = this.field.split(' ');
                order = order == "asc";
                if (!this.show) return;
                const packs = await API.getPacks(this.query, {
                    field: field,
                    order: order,
                    count: 10,
                    offset: this.offset
                });
                this.packsView.push(...packs);
            },
            search() {
                this.packsView = [];
                this.load();
            },
            loadMore() {
                this.offset += this.count
                this.load();
            }
        }
    })
    Alpine.data("gameData", () => {
        return {
            chosen: false,
            timeout: 0,
            players: [],
            name: "",
            mode: "",
            state: "",
            password: "",
            root: {
                ["@game-select.window"](event) {
                    if (event.detail.name == this.name) {
                        this.chosen = false
                        this.name = ""
                        clearTimeout(this.timeout)
                    }
                    else {
                        this.setGame(event.detail.name)
                    }
                }
            },
            setGame(name) {
                clearTimeout(this.timeout);
                getGame(name).then((game) => {
                    this.chosen = true;
                    this.players = game.players;
                    this.name = game.name;
                    this.mode = game.mode;
                    this.state = game.state;
                })
                this.timeout = setTimeout(() => {
                    this.setGame(name)
                }, 2000);
            }
        }
    })
})