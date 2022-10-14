async function logout() {
    await API.logout();
    document.location.path = "/";
    document.location.reload();
}