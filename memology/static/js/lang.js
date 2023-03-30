const userLanguage = (navigator.language || navigator.userLanguage).substr(0, 2).toLowerCase()
var langSupported = ["en","ru"]
var lang = "en"
var strings = {}

async function init() {
    if (langSupported.includes(userLanguage)) {
        lang = userLanguage
    }
    strings = await (await fetch(`/static/lang/${lang}.json`)).json()
}

function getLocalizedString(name) {
    return strings[name]
}

init()
