const baseUrl = `${document.location.protocol}//${document.location.host}/`

async function logout() {
    await API.logout();
    document.location.path = "/";
    document.location.reload();
}