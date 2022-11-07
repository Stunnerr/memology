class API {
    static basicHeaders = { "Content-Type": "application/json;charset=UTF-8" }
    static async register(username, nickname, password) {
        const res = await fetch("/api/v0/auth/register", {
            headers: this.basicHeaders,
            method: "POST", body: JSON.stringify({ username: username, nickname: nickname, password: password })
        })
        const json = await res.json()
        return json
    }

    static async login(username, password) {
        const res = await fetch("/api/v0/auth/login", {
            headers: this.basicHeaders,
            method: "POST", body: JSON.stringify({ username: username, password: password })
        })
        const json = await res.json()
        return json
    }

    static async logout() {
        await fetch("/api/v0/auth/logout", { method: "DELETE" })
    }

    static async getGames() {
        const res = await fetch("/api/v0/games/")
        const json = await res.json()
        return json.games
    }

    static async getGame(name) {
        const res = await fetch("/api/v0/games/" + name)
        const json = await res.json()
        return json.game
    }

    static async createGame(name, pid, maxPlayers, password) {
        const res = await fetch("/api/v0/games/" + name, {
            headers: this.basicHeaders,
            method: "POST",
            body: JSON.stringify({ pack_id: pid, max_players: maxPlayers, password: password })
        })
        const json = await res.json()
        return json
    }

    static async joinGame(name, password) {
        const res = await fetch(`/api/v0/games/${name}/join`, {
            headers: this.basicHeaders,
            method: "POST",
            body: JSON.stringify({ password: password })
        })
        const json = await res.json()
        return json
    }

    static async startGame(name) {
        const res = await fetch(`/api/v0/games/${name}/start`, { method: "POST" })
        const json = await res.json()
        return json
    }

    static async kickPlayer(lobby, uuid) {
        const res = await fetch(`/api/v0/games/${lobby}/players/${uuid}`, { method: "DELETE" })
        const json = await res.json()
        return json
    }

    static async leaveGame(name) {
        const res = await fetch(`/api/v0/games/${name}/leave`, { method: "DELETE" })
        const json = await res.json()
        return json
    }

    static async getUsers() {
        const res = await fetch("/api/v0/users/")
        const json = await res.json()
        return json.users
    }

    static async getUser(uuid) {
        const res = await fetch("/api/v0/users/" + uuid)
        const json = await res.json()
        return json.user
    }

    static async changePassword(oldpass, newpass) {
        const res = await fetch("/api/v0/account/password", {
            headers: this.basicHeaders,
            method: "PUT",
            body: JSON.stringify({ old_password: oldpass, new_password: newpass })
        })
        const json = await res.json()
        return json
    }

    static async changeNickname(nickname) {
        const res = await fetch("/api/v0/account/nickname", {
            headers: this.basicHeaders,
            method: "PUT",
            body: JSON.stringify({ nickname: nickname })
        })
        const json = await res.json()
        return json
    }

    static async getPacks(query = "", { author = "", field = "games", order = 0, offset = 0, count = 10 }) {
        const res = await fetch("/api/v0/packs/", {
            headers: this.basicHeaders,
            method: "POST",
            body: JSON.stringify({
                query: query,
                author: author,
                sort: {
                    field: field,
                    order: order,
                },
                offset: offset,
                count: count,
            })
        });
        return await res.json()
    }

    static async getPack(id) {
        const res = await fetch("/api/v0/packs/" + id)
        return res.json()
    }

    static async createPack(name, tags, desc) {
        const res = await fetch("/api/v0/packs/new", {
            headers: this.basicHeaders,
            method: "POST",
            body: JSON.stringify({
                name: name,
                tags: tags.split(","),
                desc: desc,
            })
        })
        const json = await res.json()
        return json.id
    }

    static async updatePack(id, name, tags, desc) {
        const res = await fetch("/api/v0/packs/" + id, {
            headers: this.basicHeaders,
            method: "POST",
            body: JSON.stringify({
                name: name,
                tags: tags.split(","),
                desc: desc,
            })
        })
        return await res.json()
    }
}