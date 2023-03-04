function showError(text) {
    window.dispatchEvent('apiError')
}

async function login(username, password) {
    json = await API.login(username, password)
    if (json.error)
        showError(json.error)
    else
        document.location.reload()
}

async function register(username, nickname, password) {
    json = await API.register(username, nickname, password)
    if (json.error)
        showError(json.error)
    else
        document.location.reload()

}