window.addEventListener("DOMContentLoaded", e => {
    const logOutButton = document.querySelector(".logout_button")

    logOutButton.addEventListener("click", e => {
        fetch("/log_out").then(response => {
            window.location.replace("/")
        })
    })
})